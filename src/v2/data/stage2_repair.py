"""Versioned native Stage 2 repair; no legacy cohort or panel is an input."""

from contextlib import ExitStack
from datetime import timedelta
import hashlib
import inspect
import json
import os
from pathlib import Path

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from scripts.stage2_native_benchmark import COLUMNS, project, training, outcomes, summaries
from src.v2.data.collections import _pin, _authenticate, _safe
from src.v2.data.ingest import connection, sql_literal
from src.v2.data.research import TARGET, QUALITY, KNOWN_REASONS
from src.v2.data.station_hour import contract_hash
from src.v2.data.station_hour_artifacts import read_station_hours, iter_station_hours, _artifact_auth

VERSION = 'STAGE2_NATIVE_REPAIR_V3'
HOUR = timedelta(hours=1)


def implementation_hash():
    paths = [Path(__file__), Path('scripts/stage2_native_benchmark.py'),
        Path('src/v2/data/research.py'), Path('src/v2/data/station_hour_artifacts.py')]
    return contract_hash({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})


def cache_keys(sources, months, start, cutoff, end, root_hash, code_hash, activity, coverage):
    train_code=code_hash['training'] if isinstance(code_hash,dict) else code_hash
    label_code=code_hash['labels'] if isinstance(code_hash,dict) else code_hash
    training_key = contract_hash(dict(sources=[s for s in sources if s['source_month'] in months],
        start=start, cutoff=cutoff, target=TARGET, quality=QUALITY, code=train_code,
        min_activity=activity, min_coverage=coverage))
    return dict(training=training_key, labels=contract_hash(dict(sources=sources,
        root=root_hash, training=training_key, end=end, code=label_code, target=TARGET, quality=QUALITY)))


def _reserve(guard, name, rows):
    if hasattr(guard, 'reserve'):
        guard.reserve(name, rows)
    guard.check()


def _files_relation(paths):
    return 'read_parquet(['+','.join(sql_literal(str(p)) for p in paths)+'],hive_partitioning=false)'


def _pin_file(path, guard):
    return guard.pin(path) if hasattr(guard, 'pin') else _pin(path, guard.check)


def _checkpoint(work, name, key, guard, produce):
    """Only authenticated completed units may survive a restart; file presence is not proof."""
    descriptor = work/(name+'.json')
    if descriptor.exists():
        receipt = json.loads(descriptor.read_text())
        if receipt['input_key'] != key:
            if not hasattr(guard,'compatible_checkpoint_key'):
                raise ValueError('checkpoint lineage differs: '+name)
            guard.compatible_checkpoint_key(name,key,receipt,descriptor)
        for pin in receipt['outputs'].values():
            _artifact_auth(pin, work, guard)
        return receipt
    folder = work/name
    if folder.exists():
        raise ValueError('uncheckpointed output requires investigation: '+name)
    folder.mkdir(parents=True)
    details = produce(folder)
    outputs = {str(p.relative_to(work)): _pin_file(p, guard) for p in sorted(folder.rglob('*')) if p.is_file()}
    receipt = dict(input_key=key, outputs=outputs, details=details)
    save_json(descriptor, receipt)
    return receipt


def _cohort(db, work, sources, policy, guard, code_key):
    start, cutoff, months, activity, coverage, partitions, row_cap = policy
    partition_files = [[] for _ in range(partitions)]
    projection_pins={}
    for source in sources:
        if source['source_month'] not in months:
            continue
        if not source['complete']: raise ValueError('training source scope is incomplete')
        name = 'training/source-'+source['source_month']
        def write(folder, source=source):
            _reserve(guard,'source_reads',source['rows'])
            _reserve(guard,'endpoint_projections',2*source['rows'])
            query = project(_files_relation([source['path']]))
            # Route by ride key, not row group: every variant must meet before reconciliation.
            db.execute(f"COPY (SELECT *,hash(coalesce(ride,record_index::VARCHAR))%{partitions} AS part "
                f"FROM ({query}) p WHERE source_month=? AND ((instant>=? AND instant<?) OR "
                "(instant IS NULL AND (len(candidates)=0 OR list_count(list_filter(candidates,t -> t>=? AND t<?))>0)))) "
                # Bound each of the 128 concurrent partition writers, not just DuckDB operators.
                f"TO {sql_literal(str(folder))} (FORMAT PARQUET,PARTITION_BY(part),ROW_GROUP_SIZE 8192,COMPRESSION ZSTD)",
                [source['source_month'], start, cutoff, start, cutoff])
            return dict(source=source, complete=True)
        checkpoint = _checkpoint(work,name,contract_hash(dict(source=source,policy=policy,transformation=code_key)),guard,write)
        for filename in checkpoint['outputs']:
            path=work/filename
            if path.suffix=='.parquet':
                part=int(path.parent.name.split('=')[1]);partition_files[part].append(path)
                projection_pins[path]=checkpoint['outputs'][filename]
    parts=[]
    for number, files in enumerate(partition_files):
        if not files: continue
        n=sum(pq.ParquetFile(p).metadata.num_rows for p in files)
        if n>row_cap: raise ValueError('training partition endpoint ceiling')
        def reduce(folder, files=files, n=n):
            # Conservative operator-read reservations include reduction, masks and cohort statistics.
            _reserve(guard,'derived_relation_reads',18*n)
            training(db,_files_relation(files),start,cutoff,months)
            db.execute('CREATE OR REPLACE TEMP VIEW classified AS '+outcomes('training_decisions'))
            summaries(db,'classified',folder,'train')
            db.execute("COPY (SELECT DISTINCT station FROM training_projected WHERE station IS NOT NULL "
                "AND identity_status NOT IN ('MISSING_STATION_ID','INVALID_STATION_ID')) TO ? (FORMAT PARQUET)",
                [str(folder/'ids.parquet')])
            db.execute('DROP VIEW classified');db.execute('DROP TABLE training_decisions');db.execute('DROP TABLE training_projected')
            return dict(projected_endpoints=n)
        part=_checkpoint(work,f'training/partition-{number}',contract_hash(dict(files=[projection_pins[p] for p in files],policy=policy,transformation=code_key)),guard,reduce)
        parts.append(work/f'training/partition-{number}')
    if not parts: raise ValueError('no training endpoints')
    counts=_files_relation([p/'train_counts.parquet' for p in parts])
    masks=_files_relation([p/'train_masks.parquet' for p in parts])
    ids=_files_relation([p/'ids.parquet' for p in parts])
    hours=int((cutoff-start)/HOUR)
    stats=db.execute(f"""WITH masks AS (SELECT DISTINCT station,direction,bucket FROM {masks}),
      mask_counts AS (SELECT station,direction,bool_or(bucket IS NULL) unknown_time_scope,
        count(*) FILTER (WHERE bucket>=? AND bucket<?) masked FROM masks GROUP BY ALL),
      activity AS (SELECT c.station,c.direction,sum(c.n)::BIGINT activity FROM {counts} c
        LEFT JOIN masks f ON c.station=f.station AND c.direction=f.direction AND c.bucket=f.bucket
        LEFT JOIN (SELECT DISTINCT station,direction FROM masks WHERE bucket IS NULL) u
          ON c.station=u.station AND c.direction=u.direction
        WHERE f.station IS NULL AND u.station IS NULL GROUP BY c.station,c.direction)
      SELECT s.station,d.direction,CASE WHEN coalesce(m.unknown_time_scope,false) THEN 0 ELSE {hours}-coalesce(m.masked,0) END eligible,
        coalesce(a.activity,0)::BIGINT activity FROM (SELECT DISTINCT station FROM {ids}) s
      CROSS JOIN (VALUES ('departures'),('arrivals')) d(direction)
      LEFT JOIN mask_counts m USING(station,direction) LEFT JOIN activity a USING(station,direction)
      ORDER BY s.station,d.direction""",[start,cutoff]).fetchall()
    summary={}
    for station,direction,eligible,total in stats:
        summary.setdefault(station,{})[direction]=[eligible/hours,total]
    summary={s:[v['departures'],v['arrivals']] for s,v in summary.items()}
    chosen=[s for s,v in summary.items() if all(c>=coverage and n>=activity for c,n in v)]
    chosen=sorted(chosen,key=lambda s:(-min(n for _,n in summary[s]),s))[:100]
    if not chosen: raise ValueError('no cohort passes predeclared thresholds')
    return dict(source_station_ids=chosen,training_summary=summary,
        training_correction_vintage_hash=contract_hash([dict(partition=p.parent.name,sha256=projection_pins[p]['sha256'])
            for files in partition_files for p in files]),
        training_sources=[s for s in sources if s['source_month'] in months],
        total_training_hours=hours,min_activity=activity,min_coverage=coverage,
        start=start.isoformat(),cutoff=cutoff.isoformat(),
        cohort_selection_measure='TRAINING_LOCAL_ENDPOINT_ACTIVITY',
        source_availability_basis='RETROSPECTIVE_HISTORICAL_OBSERVATIONS')


def _labels(db, work, sources, decisions, cohort, start, end, guard, key):
    db.execute('CREATE TEMP TABLE exceptional_identity(ride VARCHAR,first_row BIGINT,conflict BOOLEAN)')
    if decisions:
        db.executemany('INSERT INTO exceptional_identity VALUES(?,?,?)',[(k,*v) for k,v in decisions.items()])
    db.execute('CREATE TEMP TABLE selected(station VARCHAR)')
    db.executemany('INSERT INTO selected VALUES(?)',[(s,) for s in cohort['source_station_ids']])
    folders=[];pins={}
    for source in sources:
        name='labels/'+source['source_month']
        def write(folder,source=source):
            rows=0
            with ExitStack() as stack:
                writers={}
                parquet=pq.ParquetFile(source['path'])
                stack.callback(parquet.close)
                for group in range(parquet.metadata.num_row_groups):
                    size=parquet.metadata.row_group(group).num_rows
                    _reserve(guard,'source_reads',size);_reserve(guard,'endpoint_projections',2*size)
                    raw=parquet.read_row_group(group,columns=COLUMNS+['start_lat','start_lng','end_lat','end_lng'])
                    if raw.num_rows!=size: raise ValueError('source row-group population differs')
                    rows+=size;db.register('raw',raw)
                    db.execute('CREATE TEMP TABLE projected AS '+project('raw'))
                    db.execute("CREATE TEMP VIEW decisions AS SELECT p.*,CASE WHEN p.ride IS NULL THEN 'MISSING_RIDE_ID' "
                        "WHEN i.conflict THEN 'CONFLICTING_RIDE_ID' WHEN i.ride IS NOT NULL AND p.record_index<>i.first_row "
                        "THEN 'EXACT_DUPLICATE' ELSE p.row_status END row_outcome FROM projected p LEFT JOIN exceptional_identity i USING(ride)")
                    db.execute('CREATE TEMP VIEW classified AS '+outcomes('decisions'))
                    db.execute("CREATE TEMP TABLE scoped AS SELECT * EXCLUDE(outcome),CASE WHEN outcome='COUNTED' "
                        "AND (instant<? OR instant>=?) THEN 'OUTSIDE_WINDOW' WHEN outcome='COUNTED' AND station NOT IN "
                        "(SELECT station FROM selected) THEN 'OUT_OF_COHORT' ELSE outcome END outcome FROM classified",[start,end])
                    queries=dict(
                        ledger="SELECT source_month,record_index,source_manifest_id,source_member,source_row_number,direction,station,instant,candidates," 
                            "coalesce(strftime(instant,'%Y-%m'),'UNKNOWN_TIME') event_month,outcome,false replay_eligible FROM scoped",
                        counts="SELECT station,direction,date_trunc('hour',instant) bucket,count(*)::BIGINT n FROM scoped WHERE outcome='COUNTED' GROUP BY ALL",
                        masks="""SELECT DISTINCT station,direction,date_trunc('hour',t) bucket,outcome FROM classified
                          CROSS JOIN UNNEST(CASE WHEN instant IS NOT NULL THEN [instant] WHEN len(candidates)>0
                            THEN candidates ELSE [NULL::TIMESTAMPTZ] END) x(t)
                          WHERE station IN (SELECT station FROM selected) AND identity_status NOT IN ('MISSING_STATION_ID','INVALID_STATION_ID')
                            AND outcome IN ('CONFLICTING_RIDE_ID','UNRESOLVED_RIDE_ID','UNSUPPORTED_QUALITY','TEMPORAL_UNCERTAINTY')""",
                        metadata="""SELECT source_month,e.station,e.direction,min(e.instant) first_observed_endpoint,
                          max(e.instant) last_observed_endpoint,min(e.lat) min_reported_lat,max(e.lat) max_reported_lat,
                          min(e.lng) min_reported_lng,max(e.lng) max_reported_lng,count(*) observations FROM raw
                          CROSS JOIN LATERAL (VALUES ('departures',start_station_raw,started_at_utc,start_lat,start_lng,start_identity_status),
                            ('arrivals',end_station_raw,ended_at_utc,end_lat,end_lng,end_identity_status)) e(direction,station,instant,lat,lng,identity_status)
                          WHERE e.station IS NOT NULL AND e.identity_status NOT IN ('MISSING_STATION_ID','INVALID_STATION_ID')
                          GROUP BY source_month,e.station,e.direction"""
                    )
                    _reserve(guard,'derived_relation_reads',size*12)
                    for kind,query in queries.items():
                        table=db.execute(query).to_arrow_table()
                        if kind not in writers:
                            writers[kind]=stack.enter_context(pq.ParquetWriter(folder/(kind+'.parquet'),table.schema,compression='zstd'))
                        writers[kind].write_table(table)
                    db.execute('DROP TABLE scoped');db.execute('DROP VIEW classified');db.execute('DROP VIEW decisions')
                    db.execute('DROP TABLE projected');db.unregister('raw')
            if rows!=source['rows']: raise ValueError('source population differs')
            return dict(source_rows=rows,source=source,complete=True)
        receipt=_checkpoint(work,name,contract_hash(dict(source=source,labels=key)),guard,write)
        pins.update(receipt['outputs'])
        folders.append(work/name)
    return folders,pins


def execute(root, version, sources, decisions, root_hash, guard, *, training_months,
            start, cutoff, end, min_activity=1000, min_coverage=.95, partitions=128,
            partition_rows=1250000, data_scope, identity_proof=None, lock_owner=None):
    """Actual production reducer, exercised with bounded synthetic Parquet collections.

    Authentic callers must supply an authenticated complete exceptional-key proof;
    an empty/sample lookup cannot stand in for final-vintage classification.
    """
    if data_scope not in {'SYNTHETIC_FIXTURE_ONLY','AUTHENTIC_FULL_STAGE'}:
        raise ValueError('unsupported repair scope')
    if (any(t.tzinfo is None or t.utcoffset()!=timedelta(0) for t in (start,cutoff,end)) or cutoff<=start or end<cutoff or any(t.minute or t.second or t.microsecond for t in (start,cutoff,end))
            or type(partitions) is not int or partitions<1 or type(partition_rows) is not int or partition_rows<1):
        raise ValueError('invalid bounded repair policy')
    if data_scope=='AUTHENTIC_FULL_STAGE':
        if (not hasattr(guard,'auth') or guard.auth.get('execution_version')!=VERSION
                or not identity_proof or identity_proof.get('complete') is not True
                or identity_proof.get('root')!=root_hash or identity_proof.get('decisions_hash')!=contract_hash(decisions)):
            raise ValueError('authentic repair requires a new numeric grant and complete pinned identity proof')
    sources=sorted(sources,key=lambda s:s['source_month'])
    if (not sources or len({s['source_month'] for s in sources})!=len(sources)
            or not set(training_months).issubset({s['source_month'] for s in sources})
            or any(type(s['rows']) is not int or s['rows']<1 or type(s.get('complete')) is not bool for s in sources)):
        raise ValueError('invalid or incomplete source descriptor')
    complete=all(s['complete'] for s in sources)
    if data_scope=='AUTHENTIC_FULL_STAGE' and not complete:
        raise ValueError('full-stage source scope is incomplete')
    work=_safe(Path(root)/version,root);work.mkdir(exist_ok=True)
    if (work/'resource_stop.json').exists(): raise ValueError('resource stop requires explicit resolution')
    code=implementation_hash()
    transforms=dict(training=contract_hash(dict(functions=[inspect.getsource(f) for f in
        (_cohort,project,training,outcomes,summaries)],reasons=sorted(KNOWN_REASONS))),
        labels=contract_hash([inspect.getsource(f) for f in (_labels,execute,outcomes)]))
    keys=cache_keys(sources,training_months,start,cutoff,end,root_hash,transforms,min_activity,min_coverage)
    key=contract_hash(dict(keys=keys,identity=contract_hash(decisions),partitions=partitions,partition_rows=partition_rows,data_scope=data_scope))
    path=work/'accepted/manifest.json'
    lock=work/'writer.lock'
    if lock.exists() and (lock_owner is None or json.loads(lock.read_text())!=lock_owner
            or lock_owner['pid']!=os.getpid() or lock_owner['created']!=psutil.Process().create_time()):
        raise FileExistsError('existing writer requires authenticated recovery')
    if path.exists():
        ref=_pin_file(path,guard);manifest=json.loads(path.read_text())
        if manifest['input_key']!=key: raise ValueError('immutable input lineage differs')
        if sum(batch.num_rows for batch in iter_station_hours(work,ref,guard))!=manifest['rows']:
            raise ValueError('cached typed projection row count differs')
        return ref
    owner=lock_owner or dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=key)
    if lock_owner is None:
        with lock.open('x') as stream:
            json.dump(owner,stream);stream.flush();os.fsync(stream.fileno())
    db=connection(work)
    # Keeping every declared training partition open avoids repeated tiny-file rotation.
    db.execute('SET partitioned_write_max_open_files = ?',[partitions])
    success=False
    try:
        for source in sources:
            _authenticate(source,Path(root),guard.check) if data_scope=='SYNTHETIC_FIXTURE_ONLY' else guard.check()
        policy=(start,cutoff,tuple(sorted(training_months)),min_activity,min_coverage,partitions,partition_rows)
        cohort_file=work/'training_cohort.json'
        frozen=getattr(guard,'budget',{}).get('frozen_training_cohort')
        if frozen:
            cohort_path=_artifact_auth(frozen,work,guard)
            cohort=json.loads(cohort_path.read_text())
            if (cohort_path!=cohort_file or cohort['training_scope_hash']!=keys['training']
                    or cohort['training_sources']!=[s for s in sources if s['source_month'] in training_months]
                    or contract_hash({k:v for k,v in cohort.items() if k!='cohort_hash'})!=cohort['cohort_hash']):
                raise ValueError('frozen V3 cohort checkpoint differs')
        else:
            cohort=_cohort(db,work,sources,policy,guard,transforms['training'])
            cohort.update(training_scope_hash=keys['training'])
            cohort['cohort_hash']=contract_hash(cohort)
            save_json(cohort_file,cohort)
            if hasattr(guard,'budget'):
                guard.budget['frozen_training_cohort']=_pin_file(cohort_file,guard)
                guard.persist()
        folders,label_pins=_labels(db,work,sources,decisions,cohort,start,end,guard,keys['labels'])
        counts=_files_relation([p/'counts.parquet' for p in folders]);masks=_files_relation([p/'masks.parquet' for p in folders])
        ledgers=_files_relation([p/'ledger.parquet' for p in folders])
        _reserve(guard,'derived_relation_reads',sum(s['rows'] for s in sources)*8)
        # Ledger and count projections must agree at every target cell, not just in totals.
        difference=db.execute(f"""WITH a AS (SELECT station,direction,date_trunc('hour',instant) bucket,count(*)::BIGINT n
          FROM {ledgers} WHERE outcome='COUNTED' GROUP BY ALL),b AS (SELECT station,direction,bucket,sum(n)::BIGINT n
          FROM {counts} GROUP BY ALL) SELECT * FROM ((SELECT * FROM a EXCEPT ALL SELECT * FROM b)
          UNION ALL (SELECT * FROM b EXCEPT ALL SELECT * FROM a))""").fetchone()
        if difference: raise ValueError('exact ledger/count projection differs')
        quality=db.execute(f'SELECT source_month,direction,event_month,outcome,count(*)::BIGINT n FROM {ledgers} GROUP BY ALL ORDER BY ALL').fetchall()
        total=sum(s['rows'] for s in sources)
        for direction in ('departures','arrivals'):
            if sum(n for _,d,_,_,n in quality if d==direction)!=total: raise ValueError('directional disposition denominator differs')
        for source in sources:
            for direction in ('departures','arrivals'):
                if sum(n for month,d,_,_,n in quality if month==source['source_month'] and d==direction)!=source['rows']:
                    raise ValueError('monthly directional disposition denominator differs')
        scope=contract_hash(dict(root=root_hash,cohort=cohort['cohort_hash'],keys=keys,start=start,end=end))
        def output(folder):
            db.execute(f"""COPY (WITH c AS (SELECT station,direction,bucket,sum(n)::BIGINT n FROM {counts} GROUP BY ALL),
              m AS (SELECT station,direction,bucket,list(DISTINCT outcome ORDER BY outcome) reasons FROM {masks} GROUP BY ALL),
              grid AS (SELECT station,direction,bucket FROM selected CROSS JOIN (VALUES ('departures'),('arrivals')) d(direction)
                CROSS JOIN range(?::TIMESTAMPTZ,?::TIMESTAMPTZ,INTERVAL 1 HOUR) h(bucket))
              SELECT g.station source_station_id,g.direction,g.bucket bucket_start_utc,g.bucket+INTERVAL 1 HOUR bucket_end_utc,
                CASE WHEN {str(complete).lower()} AND m.reasons IS NULL AND u.reasons IS NULL THEN coalesce(c.n,0) ELSE NULL END::BIGINT snapshot_recorded_endpoint_count,
                coalesce(c.n,0)::BIGINT diagnostic_known_count,NULL::BIGINT completed_trip_count,
                {str(complete).lower()} AND m.reasons IS NULL AND u.reasons IS NULL research_eligible,
                coalesce(list_distinct(list_concat(m.reasons,u.reasons)),[]::VARCHAR[]) quality_reasons,
                '{TARGET}' target_definition_version,'{'SOURCE_SNAPSHOT_COMPLETE' if complete else 'SOURCE_INCOMPLETE'}' source_completeness,
                'NOT_VERIFIED' calendar_window_complete,'NOT_VERIFIED' historical_station_validity,
                'STATION_SERVICE_UNKNOWN' station_service_state,false provider_timezone_verified,
                ? source_scope_hash,? correction_vintage_hash FROM grid g LEFT JOIN c USING(station,direction,bucket)
                LEFT JOIN m USING(station,direction,bucket) LEFT JOIN m u ON u.station=g.station AND u.direction=g.direction AND u.bucket IS NULL
              ORDER BY g.station,g.direction,g.bucket) TO {sql_literal(str(folder/'station_hours.parquet'))} (FORMAT PARQUET,COMPRESSION ZSTD)""",
                [start,end,scope,root_hash])
            save_json(folder/'quality_summary.json',dict(denominators=dict(departures=total,arrivals=total),
                quality_counts=[dict(source_month=source,direction=d,event_month=month,outcome=o,count=n)
                    for source,d,month,o,n in quality],pending_decisions=[]))
            metadata=_files_relation([p/'metadata.parquet' for p in folders])
            db.execute(f"COPY (SELECT source_month,station source_station_id,direction,min(first_observed_endpoint) first_observed_endpoint,"
                f"max(last_observed_endpoint) last_observed_endpoint,min(min_reported_lat) min_reported_lat,max(max_reported_lat) max_reported_lat,"
                f"min(min_reported_lng) min_reported_lng,max(max_reported_lng) max_reported_lng,sum(observations)::BIGINT observations,"
                f"'SOURCE_ID_OBSERVATIONS_ONLY' identity_basis FROM {metadata} GROUP BY ALL) TO ? (FORMAT PARQUET,COMPRESSION ZSTD)",
                [str(folder/'source_id_observations.parquet')])
            return dict(rows=len(cohort['source_station_ids'])*2*int((end-start)/HOUR))
        candidate=_checkpoint(work,'candidate',key,guard,output)
        outputs={Path(p).name:pin for p,pin in candidate['outputs'].items()}
        ledger_file=work/'quality_ledger.json'
        save_json(ledger_file,dict(collection_root=root_hash,source_scope_hash=scope,sources=sources,
            training_cohort=_pin_file(cohort_file,guard),implementation_hash=code,quality_version=QUALITY,
            identity_proof=identity_proof,month_receipts=[_pin_file(work/('labels/'+s['source_month']+'.json'),guard) for s in sources]))
        # Include all provenance ledgers/masks/observations in normal-reader authentication.
        outputs.update(label_pins)
        outputs['training_cohort.json']=_pin_file(cohort_file,guard)
        lineage=dict(cohort_hash=cohort['cohort_hash'],quality_ledger=_pin_file(ledger_file,guard),
            timestamp_policy='NY_WALL_PROVISIONAL_V1',data_scope=data_scope,implementation_hash=code,
            training_scope_hash=keys['training'],label_scope_hash=keys['labels'])
        if data_scope=='AUTHENTIC_FULL_STAGE':
            lineage['pilot_gate']=dict(path=str(work/'budget.json'),authorization_sha256=guard.budget['authorization_sha256'])
        manifest=dict(format='STATION_HOURS_SNAPSHOT_V1',target=TARGET,input_key=key,lineage=lineage,
            provider_timezone_verified=False,rows=candidate['details']['rows'],outputs=outputs)
        save_json(work/'output_descriptor.json',manifest)
        path.parent.mkdir(exist_ok=True);save_json(path,manifest)
        ref=_pin_file(path,guard)
        if data_scope=='SYNTHETIC_FIXTURE_ONLY':
            if read_station_hours(work,ref,guard).num_rows!=manifest['rows']: raise ValueError('normal reader row count differs')
        success=True
        return ref
    finally:
        db.close()
        # Preserve a failed owner's lock as recovery evidence; never remove a foreign lock.
        if success and lock_owner is None and json.loads(lock.read_text())==owner:
            lock.unlink()
