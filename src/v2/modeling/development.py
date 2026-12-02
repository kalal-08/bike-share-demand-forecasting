"""One admitted development partition at a time; never collect full history."""

import pandas as pd
import duckdb
import json
import os
import time

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.forecasting.folds import literal
from src.v2.modeling.sampling import update_sample

from src.v2.modeling.consumer import read_collection
from src.v2.modeling.models import KEYS
from src.v2.modeling.pilot import BASELINES, normalize_projection


def read_partition(guard, member, features):
    historical=[x for x in features if x not in {'lead','target_local_hour','target_local_weekday','target_utc_offset_seconds'}]
    feature_columns=list(dict.fromkeys(KEYS[:-1]+['max_feature_bucket_end','feature_eligible']+historical))
    lead_columns=list(dict.fromkeys(KEYS+['target_start','target_end','label','target_definition_version']+
                                   list(BASELINES)+[x for x in features if x not in historical]))
    tables={}
    for name,columns in [('features.parquet',feature_columns),('leads.parquet',lead_columns)]:
        chunks=[batch.select(columns).to_pandas() for batch in read_collection(guard,name,members=[member])]
        tables[name]=pd.concat(chunks,ignore_index=True)
    frame=tables['leads.parquet'].merge(tables['features.parquet'],on=KEYS[:-1],how='left',validate='many_to_one')
    if (len(frame)!=len(tables['leads.parquet']) or frame.duplicated(KEYS).any()
            or (frame.max_feature_bucket_end.isna() & frame.feature_eligible.eq(True)).any()):
        raise ValueError('development feature/lead reconciliation failed')
    if not frame.target_definition_version.eq('SOURCE_SNAPSHOT_RECORDED_IDS_V1').all():
        raise ValueError('development target differs')
    guard.reserve('derived_rows',len(frame))
    return normalize_projection(frame)


def prepare_development(guard, specs, features, cap, validation_start, validation_end, *, members=None):
    """One source pass with transactional bounded samples and validation-only projections."""
    if guard.auth['scope']!='SYNTHETIC_FIXTURE_ONLY':
        admission=guard.path/'admission_status.json'
        if not admission.exists() or json.loads(admission.read_text())['status']!='PREFLIGHT_PASS_FROZEN':
            raise ValueError('full synthetic integration/preflight must pass before authentic reads')
    scope=contract_hash(dict(specs=[(n,d,c.isoformat()) for n,d,c in specs],features=features,cap=cap,
        validation=[validation_start.isoformat(),validation_end.isoformat()],collection=guard.auth['collection']))
    selected = guard.auth['members'] if members is None else list(members)
    if not selected or len(set(selected)) != len(selected) or not set(selected) <= set(guard.auth['members']):
        raise ValueError('replay members exceed authorized collection')
    lease=guard.path/'development.lock'
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(),scope=scope),stream);stream.flush();os.fsync(stream.fileno())
    owns=not (hasattr(guard,'thread') and guard.thread.is_alive())
    try:
        if owns: guard.start()
        with duckdb.connect(str(guard.path/'samples.duckdb')) as db:
            db.execute(f"SET memory_limit='{guard.limits['duckdb_memory_bytes']}B'")
            db.execute(f"SET max_temp_directory_size='{guard.limits['duckdb_spill_bytes']}B'")
            db.execute('SET threads=2');db.execute("SET TimeZone='UTC'")
            db.execute('SET temp_directory='+literal(str(guard.path/'sample_spill')))
            db.execute('CREATE TABLE IF NOT EXISTS completed_members(member VARCHAR PRIMARY KEY,scope VARCHAR,receipt VARCHAR)')
            for member in selected:
                done=db.execute('SELECT scope FROM completed_members WHERE member=?',[member]).fetchone()
                if done:
                    if done[0]!=scope: raise ValueError('development checkpoint scope differs')
                    continue
                intent=guard.path/(member+'_source_intent.json')
                if intent.exists(): raise ValueError('uncheckpointed development source attempt; no automatic reread')
                save_json(intent,dict(member=member,scope=scope))
                frame=read_partition(guard,member,features)
                validation=frame.loc[frame.origin_utc.ge(validation_start)&frame.origin_utc.lt(validation_end)]
                pin=None
                if len(validation):
                    reserve_phase(guard,output_bytes=len(validation)*1024)
                    path=guard.path/(member+'_validation.parquet');validation.to_parquet(path,index=False)
                    pin=guard.pin(path)
                db.execute('BEGIN TRANSACTION')
                try:
                    for name,direction,cutoff in specs:
                        update_sample(db,guard,name,frame,cutoff,direction,cap,persistent=True)
                    db.execute('INSERT INTO completed_members VALUES(?,?,?)',[member,scope,json.dumps(dict(validation=pin,rows=len(frame)))])
                    db.execute('COMMIT')
                except BaseException:
                    db.execute('ROLLBACK');raise
                # Release replaced sample blocks after the atomic member commit.
                db.execute('CHECKPOINT')
                count=db.execute('SELECT count(*) FROM completed_members').fetchone()[0]
                save_json(guard.path/'development_progress.json',dict(completed=count,total=len(guard.auth['members']),scope=scope))
                guard.check()
    finally:
        if owns: guard.stop()
        lease.rename(guard.path/f'development_owner_{time.time_ns()}.json')
