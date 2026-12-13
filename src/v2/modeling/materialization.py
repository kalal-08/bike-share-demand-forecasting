"""Create only missing Stage 4 holdout partitions from an accepted Stage 2 panel."""

from datetime import timedelta
import json
from pathlib import Path

import duckdb

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.data.station_hour_artifacts import _read_manifest
from src.v2.data.verification import reserve_phase
from src.v2.forecasting.features import FeaturePolicy,create_features
from src.v2.forecasting.folds import literal
from src.v2.forecasting.origins import create_origins,validate_panel
from src.v2.modeling.controller import authenticate_holdout_decisions
from src.v2.modeling.holdout import build_holdout_leads


def materialize_holdout(guard,start,end,block,decisions):
    frozen=authenticate_holdout_decisions(guard,block.role,decisions)
    if not block.start<=start<end<=block.end or end-start>timedelta(hours=24):
        raise ValueError('holdout partition is outside its approved window')
    if guard.auth['scope']!='SYNTHETIC_FIXTURE_ONLY':
        if json.loads((guard.path/'admission_status.json').read_text())['status']!='PREFLIGHT_PASS_FROZEN':
            raise ValueError('authentic materialization requires full preflight')
    scope=contract_hash(dict(start=start.isoformat(),end=end.isoformat(),block=[block.role,block.start.isoformat(),block.end.isoformat()],
        stage2=guard.auth['stage2_manifest'],stations=guard.auth['stations'],decisions=frozen))
    work=guard.path/'holdout';work.mkdir(exist_ok=True)
    name=block.role+'_'+start.strftime('%Y%m%dT%H')
    descriptor=work/(name+'.json');output=work/(name+'.parquet');intent=work/(name+'_intent.json')
    if descriptor.exists():
        saved=json.loads(descriptor.read_text())
        if saved['scope']!=scope: raise ValueError('holdout checkpoint scope differs')
        guard.authenticate(saved['output'],guard.path);return saved['output']
    if intent.exists() or output.exists(): raise ValueError('uncheckpointed holdout source attempt; no silent reparse')
    source_root=Path(guard.auth['stage2_manifest']['path']).parent.parent
    source=_read_manifest(source_root,guard.auth['stage2_manifest'],guard)
    synthetic=source['lineage']['data_scope']=='SYNTHETIC_FIXTURE_ONLY'
    if synthetic!=(guard.auth['scope']=='SYNTHETIC_FIXTURE_ONLY') or source['target']!='SOURCE_SNAPSHOT_RECORDED_IDS_V1':
        raise ValueError('holdout source scope or target differs')
    cohort=json.loads(guard.authenticate(source['outputs']['training_cohort.json'],source_root).read_text())
    if cohort['cohort_hash']!=guard.auth['cohort'] or set(cohort['source_station_ids'])!=set(guard.auth['stations']):
        raise ValueError('holdout cohort differs')
    panel=source['outputs']['station_hours.parquet'];guard.authenticate(panel,source_root)
    rows=int((end-start).total_seconds()//3600)*len(guard.auth['stations'])*2*24
    reserve_phase(guard,spill_bytes=guard.limits['duckdb_spill_bytes'],output_bytes=rows*1024)
    guard.reserve('input_rows',source['rows']);guard.reserve('input_bytes',panel['bytes'])
    guard.reserve('derived_rows',rows*24)
    save_json(intent,dict(scope=scope,source=panel,reserved_rows=source['rows']))
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'");db.execute('SET threads=2')
        db.execute(f"SET memory_limit='{guard.limits['duckdb_memory_bytes']}B'")
        db.execute(f"SET max_temp_directory_size='{guard.limits['duckdb_spill_bytes']}B'")
        db.execute('SET temp_directory='+literal(str(guard.path/'holdout_spill')))
        lower=start-timedelta(hours=168);upper=min(end+timedelta(hours=23),block.end)
        ids=','.join(literal(s) for s in guard.auth['stations'])
        db.execute(f'''CREATE TEMP TABLE panel AS SELECT * FROM read_parquet({literal(panel['path'])})
          WHERE source_station_id IN ({ids}) AND bucket_start_utc>={literal(lower.isoformat())}::TIMESTAMPTZ
          AND bucket_start_utc<{literal(upper.isoformat())}::TIMESTAMPTZ''')
        validate_panel(db)
        create_origins(db,tuple(guard.auth['stations']),start,end,max_origins=rows//24)
        create_features(db,FeaturePolicy((1,24,168),(24,168),24))
        build_holdout_leads(db,block,frozen)
        count=db.execute('SELECT count(*) FROM holdout_leads').fetchone()[0]
        if count!=rows: raise ValueError('holdout scheduled grid differs')
        db.execute('COPY holdout_leads TO ? (FORMAT PARQUET,COMPRESSION ZSTD)',[str(output)])
    pin=guard.pin(output);save_json(descriptor,dict(scope=scope,output=pin,rows=rows))
    return pin
