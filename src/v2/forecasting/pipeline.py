"""One bounded native partition; authentic invocation requires a matching new grant."""

from datetime import datetime, timedelta
from dataclasses import asdict
from copy import deepcopy
import hashlib
import inspect
import json
import os
from pathlib import Path
import time

import duckdb
import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.data.ingest import timed_operation
from src.v2.forecasting.artifacts import admit_input, code_hashes, publish
from src.v2.forecasting.baselines import create_leads
from src.v2.forecasting.features import FeaturePolicy, create_features
from src.v2.forecasting.folds import EvaluationPlan, RollingFold, TimeBlock, literal
from src.v2.forecasting.origins import create_origins, origin_population, validate_panel


def evaluation_plan(value):
    instant=datetime.fromisoformat
    return EvaluationPlan(tuple(TimeBlock(b['role'],instant(b['start']),instant(b['end'])) for b in value['blocks']),
        tuple(RollingFold(f['name'],instant(f['fit_cutoff']),instant(f['start']),instant(f['end'])) for f in value['folds']),
        instant(value['cohort_cutoff']))


def load_input(db, manifest, stations, start, end, guard):
    """Materialize a small reusable source projection, not another historical collection."""
    source=manifest['outputs']['station_hours.parquet']
    scope=dict(source=source,stations=stations,start=start.isoformat(),end=end.isoformat(),
        projection=hashlib.sha256(inspect.getsource(load_input).encode()).hexdigest())
    key=contract_hash(scope)
    work=guard.path/('input_'+key[:24]);work.mkdir(exist_ok=True)
    path=work/'panel.parquet';descriptor=work/'input_descriptor.json'
    if descriptor.exists():
        saved=json.loads(descriptor.read_text())
        if saved['input_key']!=key:raise ValueError('input checkpoint scope differs')
        guard.authenticate(saved['output'],guard.path)
    else:
        if path.exists():raise ValueError('uncheckpointed input cannot be silently rebuilt')
        # Charge the entire physical panel even when Parquet pruning reduces actual I/O.
        guard.reserve('input_rows',manifest['rows']);guard.reserve('input_bytes',source['bytes'])
        max_rows=int((end-start).total_seconds()//3600)*len(stations)*2
        reserve_phase(guard,spill_bytes=guard.limits['duckdb_spill_bytes'],output_bytes=max_rows*512+65536)
        save_json(work/'input_intent.json',dict(input_key=key,scope=scope,maximum_logical_rows=max_rows))
        ids=','.join(literal(s) for s in stations)
        query=f"""SELECT source_station_id,direction,bucket_start_utc,bucket_end_utc,
          snapshot_recorded_endpoint_count,research_eligible,target_definition_version,quality_reasons
          FROM read_parquet({literal(source['path'])}) WHERE source_station_id IN ({ids})
          AND bucket_start_utc>={literal(start.isoformat())}::TIMESTAMPTZ
          AND bucket_start_utc<{literal(end.isoformat())}::TIMESTAMPTZ"""
        db.execute(f'COPY ({query}) TO ? (FORMAT PARQUET,COMPRESSION ZSTD)',[str(path)])
        save_json(work/'input_pending.json',dict(input_key=key,path=str(path),metadata=guard.metadata(path)))
        rows=pq.ParquetFile(path).metadata.num_rows
        if rows>max_rows:raise ValueError('source projection exceeds the declared grid')
        save_json(descriptor,dict(input_key=key,scope=scope,rows=rows,output=guard.pin(path)))
    db.execute(f'CREATE OR REPLACE TEMP VIEW panel AS SELECT * FROM read_parquet({literal(str(path))})')
    return json.loads(descriptor.read_text())['rows']


def execute_partition(guard, version, contract):
    if guard.auth['scope']!='SYNTHETIC_FIXTURE_ONLY' and guard.auth.get('contract_hash')!=contract_hash(contract):
        raise ValueError('scientific contract lacks the matching numeric approval')
    contract=json.loads(json.dumps(contract,default=lambda v:v.isoformat() if isinstance(v,datetime) else asdict(v)))
    policy=FeaturePolicy(tuple(contract['features']['lags']),tuple(contract['features']['windows']),contract['features']['recent_window'])
    plan=evaluation_plan(contract['evaluation']);schedule=contract['schedule']
    start,end=datetime.fromisoformat(schedule['start']),datetime.fromisoformat(schedule['end'])
    count=origin_population(tuple(contract['stations']),start,end,max_origins=guard.limits['origin_rows'],step_hours=schedule['step_hours'])
    if (guard.auth['scope']=='AUTHENTIC_PILOT_ONLY'
            and (plan.role(start)!='validation' or plan.role(end-timedelta(hours=1))!='validation')):
        raise ValueError('authentic pilot must stay in its predeclared validation block')
    expected_code=guard.auth.get('execution_code_hashes')
    if expected_code and expected_code!=code_hashes():raise ValueError('executed revision differs')
    lease_dir=guard.path/'execution';lease_dir.mkdir(exist_ok=True)
    owner=dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=contract_hash(contract))
    lease=lease_dir/'writer.lock'
    with lease.open('x') as stream:
        json.dump(owner,stream);stream.flush();os.fsync(stream.fileno())
    guard.stopped.clear()
    try:
        guard.start()
        source_root=Path(guard.auth['input_root']).resolve();source=contract['source']
        if source.get('closure'):
            with timed_operation(guard.path,'prior_authentication_proofs'):
                guard.import_stage2_proofs(source_root,source['closure'],source['collection_hash'])
        with timed_operation(guard.path,'input_admission'):
            manifest=admit_input(source_root,source['manifest'],guard,cohort_hash=source['cohort_hash'],
                cohort_file_hash=source['cohort_file_hash'],collection_hash=source['collection_hash'])
        cohort=json.loads(Path(manifest['outputs']['training_cohort.json']['path']).read_text())
        if not set(contract['stations'])<=set(cohort['source_station_ids']):
            raise ValueError('requested IDs are outside the frozen cohort')
        if (guard.auth['scope']!='SYNTHETIC_FIXTURE_ONLY'
                and datetime.fromisoformat(cohort['cutoff'])!=plan.cohort_cutoff):
            raise ValueError('evaluation does not preserve the frozen cohort cutoff')
        if (guard.path/version/'manifest.json').exists():
            return publish(None,guard.path,version,contract,guard)
        guard.reserve('origin_rows',count);guard.reserve('lead_rows',count*24)
        memory=guard.limits['duckdb_memory_bytes'];spill=guard.limits['duckdb_spill_bytes']
        if memory>=guard.max_rss or spill>=guard.max_disk:raise ValueError('native resource bounds do not fit')
        with duckdb.connect() as db:
            db.execute(f"SET memory_limit='{memory}B'");db.execute(f"SET max_temp_directory_size='{spill}B'")
            db.execute(f"SET temp_directory={literal(str(guard.path/'duckdb_spill'))}")
            db.execute("SET threads=2");db.execute("SET TimeZone='UTC'")
            db.execute('SET autoinstall_known_extensions=false')
            lookback=max((*policy.lags,*policy.windows,policy.recent_window,168))
            with timed_operation(guard.path,'scoped_input_projection'):
                logical=load_input(db,manifest,contract['stations'],start-timedelta(hours=lookback),end+timedelta(hours=23),guard)
            validate_panel(db)
            create_origins(db,tuple(contract['stations']),start,end,max_origins=count,step_hours=schedule['step_hours'])
            # A declared logical-work reservation, not a claim about internal engine row visits.
            guard.reserve('derived_rows',logical*12+count*24*20)
            reserve_phase(guard,spill_bytes=spill,output_bytes=count*24*1024)
            with timed_operation(guard.path,'origin_features'):
                guard.check();create_features(db,policy);guard.check()
            with timed_operation(guard.path,'leads_baselines_labels'):
                create_leads(db,policy,plan);guard.check()
            if db.execute('SELECT count(*)-count(DISTINCT(source_station_id,direction,origin_utc,lead)) FROM leads').fetchone()[0]:
                raise ValueError('origin/lead uniqueness differs')
            with timed_operation(guard.path,'verification_publication'):
                return publish(db,guard.path,version,contract,guard)
    except BaseException as exc:
        save_json(guard.path/f'failed_execution_{time.time_ns()}.json',dict(reason=str(exc),owner=owner,counters=guard.budget['counters']))
        raise
    finally:
        save_json(guard.path/'resource_measurements.json',guard.measurements())
        if hasattr(guard,'thread'):guard.stop()
        if lease.exists():
            lease.rename(lease_dir/f'completed_owner_{time.time_ns()}.json')
