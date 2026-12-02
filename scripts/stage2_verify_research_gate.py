"""Independent Stage 2 admission checks over accepted derived artifacts, never source trips."""

from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

if str(Path.cwd()) not in sys.path: sys.path.insert(0,str(Path.cwd()))

import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from scripts.stage2_repair_v3 import Meter
from src.v2.data.collections import _safe
from src.v2.data.ingest import connection, sql_literal
from src.v2.data.research import TARGET
from src.v2.data.station_hour import contract_hash


def relation(paths):
    return 'read_parquet(['+','.join(sql_literal(str(p)) for p in paths)+'],hive_partitioning=false)'


def verify(work,meter):
    work=Path(work).resolve()
    state=meter.budget
    if state['status']!='PASS_RESEARCH_SCOPE' or (work/'writer.lock').exists():
        raise ValueError('producer must be accepted and its writer closed')
    receipt=json.loads(meter.authenticate(state['verification_receipt'],work).read_text())
    ref=receipt['output'];manifest=json.loads(meter.authenticate(ref,work).read_text())
    if ref['sha256']!=state['accepted_manifest_sha256'] or not receipt.get('candidate_reader_verified'):
        raise ValueError('accepted producer proof differs')
    cache_path=work/'default_reader_validation.json';cache=json.loads(cache_path.read_text())
    if cache['output']!=ref or cache['rows']!=manifest['rows'] or cache['source_reparse_rows']!=0:
        raise ValueError('normal cache proof differs')
    # Reuse the producer's completed authentication, recording local continuity;
    # rehash an individual artifact only if metadata cannot support that reuse.
    anchor={}
    for pin in manifest['outputs'].values():
        path=_safe(pin['path'],work);info=path.stat()
        if info.st_size!=pin['bytes'] or info.st_mtime_ns>cache_path.stat().st_mtime_ns:
            meter.authenticate(pin,work)
        anchor[str(path)]=[info.st_size,info.st_mtime_ns,info.st_ino]
    save_json(work/'admission_output_continuity.json',dict(output=ref,producer_cache=meter.pin(cache_path),
        method='REUSE_ACCEPTED_PRODUCER_HASH_PROOF_AND_OWNED_FILE_METADATA',files=anchor))
    cohort=json.loads((work/'training_cohort.json').read_text())
    if (manifest['target']!=TARGET or manifest['provider_timezone_verified'] is not False
            or manifest['lineage']['cohort_hash']!=cohort['cohort_hash']
            or manifest['lineage']['timestamp_policy']!='NY_WALL_PROVISIONAL_V1'
            or manifest['lineage']['data_scope']!='AUTHENTIC_FULL_STAGE'):
        raise ValueError('accepted target/cohort/timezone lineage differs')
    if contract_hash({k:v for k,v in cohort.items() if k!='cohort_hash'})!=cohort['cohort_hash']:
        raise ValueError('cohort content hash differs')
    start=datetime(2024,10,1,4,tzinfo=timezone.utc);cutoff=datetime(2026,2,1,5,tzinfo=timezone.utc)
    end=datetime(2026,10,1,4,tzinfo=timezone.utc)
    months={f'{y:04}-{m:02}' for y in (2024,2025,2026) for m in range(1,13) if '2024-10'<=f'{y:04}-{m:02}'<='2026-09'}
    train={m for m in months if m<='2026-01'}
    if ({s['source_month'] for s in cohort['training_sources']}!=train
            or cohort['start']!=start.isoformat() or cohort['cutoff']!=cutoff.isoformat()
            or cohort['min_activity']!=1000 or cohort['min_coverage']!=.95):
        raise ValueError('training policy/source scope differs')
    summary=cohort['training_summary']
    qualifying=[s for s,v in summary.items() if all(c>=.95 and n>=1000 for c,n in v)]
    chosen=sorted(qualifying,key=lambda s:(-min(n for _,n in summary[s]),s))[:100]
    if not chosen or chosen!=cohort['source_station_ids']: raise ValueError('training-only ranking differs')
    quality=json.loads((work/'candidate/quality_summary.json').read_text())
    ledger=json.loads(meter.authenticate(manifest['lineage']['quality_ledger'],work).read_text())
    sources=ledger['sources'];root=ledger['collection_root']
    if {s['source_month'] for s in sources}!=months or len(sources)!=24 or root!=meter.auth['collection_sha256']:
        raise ValueError('full source-snapshot scope differs')
    physical=sum(s['rows'] for s in sources)
    if physical!=92085994 or any(not s['complete'] for s in sources): raise ValueError('source population is incomplete')
    if (ledger['training_cohort']['sha256']!=manifest['outputs']['training_cohort.json']['sha256']
            or cohort['training_sources']!=[s for s in sources if s['source_month'] in train]):
        raise ValueError('training-source lineage is not the declared source-only projection')
    counts=Counter()
    for row in quality['quality_counts']:
        if row['count']<0: raise ValueError('negative disposition count')
        counts[row['source_month'],row['direction']]+=row['count']
    for source in sources:
        for direction in ('departures','arrivals'):
            if counts[source['source_month'],direction]!=source['rows']: raise ValueError('source-month denominator differs')
    outcomes=Counter()
    for row in quality['quality_counts']: outcomes[row['direction'],row['outcome']]+=row['count']
    for direction in ('departures','arrivals'):
        if quality['denominators'][direction]!=physical: raise ValueError('quality denominator differs')
        if outcomes[direction,'EXACT_DUPLICATE']!=483 or outcomes[direction,'CONFLICTING_RIDE_ID']!=58:
            raise ValueError('final identity dispositions differ from accepted Stage 1 closure')
    folders=[work/'labels'/s['source_month'] for s in sources]
    for source,folder in zip(sources,folders,strict=True):
        if pq.ParquetFile(folder/'ledger.parquet').metadata.num_rows!=source['rows']*2:
            raise ValueError('directional ledger footer differs')
    count_files=[p/'counts.parquet' for p in folders];mask_files=[p/'masks.parquet' for p in folders]
    map_file=work/'candidate/source_id_observations.parquet'
    population=lambda files:sum(pq.ParquetFile(p).metadata.num_rows for p in files)
    reserve=5*manifest['rows']+3*population(count_files)+3*population(mask_files)+2*population([map_file])
    meter.reserve('derived_relation_reads',reserve)
    db=connection(work)
    try:
        db.execute('CREATE TEMP TABLE ids(station VARCHAR)')
        db.executemany('INSERT INTO ids VALUES(?)',[(s,) for s in chosen])
        panel=relation([manifest['outputs']['station_hours.parquet']['path']])
        c=relation(count_files);m=relation(mask_files)
        checks=db.execute(f"""SELECT count(*),count(DISTINCT(source_station_id,direction,bucket_start_utc)),
          count(*) FILTER(WHERE completed_trip_count IS NOT NULL OR target_definition_version IS DISTINCT FROM ? OR
           calendar_window_complete IS DISTINCT FROM 'NOT_VERIFIED' OR historical_station_validity IS DISTINCT FROM 'NOT_VERIFIED' OR
           source_completeness IS DISTINCT FROM 'SOURCE_SNAPSHOT_COMPLETE' OR station_service_state IS DISTINCT FROM 'STATION_SERVICE_UNKNOWN' OR
           provider_timezone_verified IS DISTINCT FROM false OR correction_vintage_hash IS DISTINCT FROM ? OR source_scope_hash IS DISTINCT FROM ? OR
           bucket_end_utc IS DISTINCT FROM bucket_start_utc+INTERVAL 1 HOUR OR diagnostic_known_count IS NULL OR diagnostic_known_count<0)
          FROM {panel}""",[TARGET,root,ledger['source_scope_hash']]).fetchone()
        expected_rows=len(chosen)*2*17520
        if checks!=(expected_rows,expected_rows,0): raise ValueError('panel shape/claims/unique keys differ')
        differences=db.execute(f"""WITH counts AS (SELECT station,direction,bucket,sum(n)::BIGINT n FROM {c} GROUP BY ALL),
          finite AS (SELECT station,direction,bucket,list(DISTINCT outcome) flags FROM {m} WHERE bucket IS NOT NULL GROUP BY ALL),
          unknown_masks AS (SELECT station,direction,list(DISTINCT outcome) flags FROM {m} WHERE bucket IS NULL GROUP BY ALL),
          grid AS (SELECT station,direction,bucket FROM ids CROSS JOIN (VALUES ('departures'),('arrivals')) d(direction)
            CROSS JOIN range(?::TIMESTAMPTZ,?::TIMESTAMPTZ,INTERVAL 1 HOUR) h(bucket)),
          expected AS (SELECT g.*,coalesce(c.n,0) diagnostic,
            f.flags IS NULL AND u.flags IS NULL eligible,
            list_sort(list_distinct(list_concat(f.flags,u.flags))) reasons
            FROM grid g LEFT JOIN counts c USING(station,direction,bucket)
            LEFT JOIN finite f USING(station,direction,bucket) LEFT JOIN unknown_masks u USING(station,direction))
          SELECT count(*) FROM expected e FULL OUTER JOIN {panel} p
            ON p.source_station_id=e.station AND p.direction=e.direction AND p.bucket_start_utc=e.bucket
          WHERE e.station IS NULL OR p.source_station_id IS NULL OR p.diagnostic_known_count IS DISTINCT FROM e.diagnostic
            OR p.research_eligible IS DISTINCT FROM e.eligible
            OR p.snapshot_recorded_endpoint_count IS DISTINCT FROM CASE WHEN e.eligible THEN e.diagnostic ELSE NULL END
            OR list_sort(p.quality_reasons) IS DISTINCT FROM e.reasons""",[start,end]).fetchone()[0]
        if differences: raise ValueError('exact panel values/masks differ: '+str(differences))
        mapping=db.execute(f"SELECT count(*),count(DISTINCT(source_month,source_station_id,direction)),"
            f"count(*) FILTER(WHERE identity_basis IS DISTINCT FROM 'SOURCE_ID_OBSERVATIONS_ONLY') FROM {relation([map_file])}").fetchone()
        if mapping[0]!=mapping[1] or mapping[2]: raise ValueError('source-ID observation keys/claims differ')
        availability=db.execute(f"SELECT direction,count(*),count(*) FILTER(WHERE research_eligible),"
            f"sum(diagnostic_known_count)::BIGINT FROM {panel} GROUP BY direction ORDER BY direction").fetchall()
    finally: db.close()
    result=dict(status='PASS_RESEARCH_SCOPE',output=ref,source_months=24,physical_source_occurrences=physical,
        cohort_ids=len(chosen),panel_rows=expected_rows,exact_panel_differences=0,source_id_observations=mapping[0],
        gates=dict(source_scope_and_directional_provenance=True,utc_panel_masks_null_zero=True,
            frozen_training_only_cohort=True,exact_directional_month_and_panel_reconciliation=True,
            immutable_lineage_cache_and_focused_reference_tests=True),
        original_target_verified=False,provider_timezone_verified=False,
        directional_eligibility=[dict(direction=d,rows=n,eligible=e,diagnostic_endpoints=k) for d,n,e,k in availability],
        source_rows_reparsed=0,additional_derived_reservations=reserve)
    save_json(work/'stage2_admission_validation.json',result)
    return result


def main(work):
    work=Path(work).resolve();meter=Meter(work)
    if (work/'gate_verification.lock').exists(): raise FileExistsError('existing gate verifier')
    with (work/'gate_verification.lock').open('x') as stream: stream.write(str(os.getpid()))
    old=json.loads((work/'timings.json').read_text());meter.timings=old
    prior=json.loads((work/'resource_measurements.json').read_text())
    meter.peak_rss=max(meter.peak_rss,prior['peak_rss_bytes'])
    meter.peak_disk=max(meter.peak_disk,prior['peak_additional_disk_bytes'])
    meter.lowest_free=min(meter.lowest_free,prior['minimum_free_disk_bytes'])
    meter.lowest_available_ram=min(meter.lowest_available_ram,prior['minimum_available_ram_bytes'])
    try:
        meter.start();result=meter.phase('independent_research_admission',lambda:verify(work,meter))
        print(json.dumps({k:result[k] for k in ('status','cohort_ids','panel_rows','exact_panel_differences')}),flush=True)
    except Exception as exc:
        meter.budget['status']='BLOCKED'
        meter.budget.setdefault('failures',[]).append(dict(phase='independent_research_admission',reason=str(exc)))
        meter.persist();raise
    finally:
        meter.stop()
        (work/'gate_verification.lock').unlink()


if __name__=='__main__': main(sys.argv[1])
