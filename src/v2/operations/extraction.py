"""One projected source scan, pinned ride decisions and a reusable linked-trip cache."""

from collections import Counter
from datetime import datetime
import math
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from src.v2.contracts.scenario import Scenario, Trip, ReplaySource, identifier
from src.v2.operations.artifacts import pin
from src.v2.operations.events import admit_trips

FIELDS=('record_index ride_id_raw ride_id_dedup_key content_sha256 source_month source_zip_sha256 '
    'source_member source_member_sha256 source_row_number started_at_raw ended_at_raw started_at_utc '
    'ended_at_utc start_time_status end_time_status start_station_raw end_station_raw '
    'start_identity_status end_identity_status reason_codes').split()


def save_scoped_rows(path,rows):
    save_json(path,[{k:(v.isoformat() if isinstance(v,datetime) else v) for k,v in row.items()} for row in rows])


def load_scoped_rows(path):
    rows=json.loads(Path(path).read_text(encoding='utf-8'))
    return [{k:(datetime.fromisoformat(v) if k in ('started_at_utc','ended_at_utc') and v else v)
        for k,v in row.items()} for row in rows]


def extract_once(path,scenario,meter,*,expected_rows,max_scoped=20000,source_month='2026-02',with_geometry=False):
    """Vectorize global masks; only scoped records cross into Python trip handling."""
    meter.reserve('source_rows',expected_rows);meter.reserve('source_bytes',Path(path).stat().st_size)
    selected=[];total=outside=0;flags=Counter()
    with pq.ParquetFile(path) as source:
        if source.metadata.num_rows!=expected_rows:raise ValueError('source row metadata differs')
        columns=FIELDS+(['start_lat','start_lng','end_lat','end_lng'] if with_geometry else [])
        for batch in source.iter_batches(batch_size=16384,columns=columns,use_threads=False):
            meter.check();meter.reserve('derived_rows',3*batch.num_rows)
            table=pa.Table.from_batches([batch]);n=table.num_rows;total+=n
            if pc.any(pc.fill_null(pc.not_equal(table['source_month'],source_month),True)).as_py():raise ValueError('source month differs')
            relevant=[]
            for side,time_name in [('start','started_at_utc'),('end','ended_at_utc')]:
                ids=table[side+'_station_raw'];times=table[time_name]
                unresolved=pc.or_(pc.is_null(times),pc.fill_null(pc.not_equal(table[side+'_time_status'],'UNAMBIGUOUS'),True))
                valid_id=pc.fill_null(pc.and_(pc.not_equal(pc.utf8_trim_whitespace(ids),''),
                    pc.invert(pc.match_substring_regex(ids,r'[\x00-\x1f]'))),False)
                assigned=pc.and_(valid_id,pc.fill_null(pc.equal(table[side+'_identity_status'],
                    'HISTORICAL_VALIDITY_UNVERIFIED'),False))
                flags[side+'_time_unresolved']+=pc.sum(pc.cast(unresolved,pa.int64())).as_py()
                flags[side+'_id_unassigned']+=n-pc.sum(pc.cast(assigned,pa.int64())).as_py()
                in_window=pc.fill_null(pc.and_(pc.greater_equal(times,pa.scalar(scenario.origin)),
                    pc.less(times,pa.scalar(scenario.end))),False)
                # Unknown event times at a selected node cannot be filtered out as irrelevant.
                relevant.append(pc.and_(pc.is_in(ids,value_set=pa.array(list(scenario.capacities))),
                    pc.or_(unresolved,in_window)))
            subset=table.filter(pc.or_(*relevant));outside+=n-subset.num_rows
            if len(selected)+subset.num_rows>max_scoped:raise ValueError('scoped occurrence limit exceeded')
            selected.extend(subset.to_pylist())
    if total!=expected_rows or total!=outside+len(selected):raise ValueError('source reconciliation differs')
    if len({r['record_index'] for r in selected})!=len(selected):raise ValueError('repeated scoped source occurrence')
    summary=dict(source_rows=total,outside_scope_rows=outside,scoped_occurrences=len(selected),
        global_quality_flags=dict(flags),scope='SELECTED_NODE_EVENT_WINDOW_OR_UNRESOLVED_NODE_TIME',
        limitation='Unassigned endpoints are diagnostic source counts, not invented flows or proven calendar totals.')
    if with_geometry:summary['geometry_columns_read']=True
    return selected,summary


def reported_coordinates(rows,trips,scenario):
    """First valid paired observation by ordinal/endpoint; evaluation/display only, never costs."""
    records={r['record_index']:r for r in rows};result={n:dict(latitude=None,longitude=None,status='UNAVAILABLE',
        used_for_planning=False,rights='NOT_VERIFIED') for n in scenario.capacities}
    for trip in sorted(trips,key=lambda t:t.provenance['record_index']):
        if trip.identity_status not in ('REPRESENTATIVE','OCCURRENCE_ONLY'):continue
        row=records[trip.provenance['record_index']]
        for side,node,instant,time_status,id_status in [('start',trip.start_id,trip.start,trip.start_time_status,trip.start_id_status),
                ('end',trip.end_id,trip.end,trip.end_time_status,trip.end_id_status)]:
            if (node not in result or result[node]['latitude'] is not None or instant is None
                    or not scenario.origin<=instant<scenario.end or time_status!='UNAMBIGUOUS' or id_status!='SUPPORTED_RECORDED_ID'):continue
            lat=row.get(side+'_lat');lng=row.get(side+'_lng')
            if (any(type(v) not in (int,float) or not math.isfinite(v) for v in (lat,lng))
                    or not -90<=lat<=90 or not -180<=lng<=180):continue
            result[node]=dict(latitude=lat,longitude=lng,status='PAIRED_SOURCE_REPORTED_UNVERIFIED_PHYSICAL_IDENTITY',
                used_for_planning=False,rights='NOT_VERIFIED',observed_at_utc=instant.isoformat(),
                record_index=row['record_index'],endpoint=side,provenance=dict(trip.provenance),
                selection_rule='FIRST_VALID_SCOPED_ENDPOINT_BY_RECORD_INDEX_START_BEFORE_END_V1')
    return result


def classify_trips(rows,decisions):
    trips=[]
    for row in rows:
        key=row['ride_id_dedup_key'];status='OCCURRENCE_ONLY'
        if key is not None:
            if key not in decisions:raise ValueError('missing pinned identity decision')
            content,first,conflict,count=decisions[key]
            status='CONFLICTING_RIDE_ID' if conflict else 'EXACT_DUPLICATE' if first!=row['record_index'] else 'REPRESENTATIVE'
            if not conflict and bytes(content).hex()!=row['content_sha256']:raise ValueError('pinned content differs')
        def identity(side):
            return ('SUPPORTED_RECORDED_ID' if row[side+'_identity_status']=='HISTORICAL_VALIDITY_UNVERIFIED'
                and identifier(row[side+'_station_raw']) else row[side+'_identity_status'])
        trips.append(Trip(occurrence_id='record:'+str(row['record_index']),ride_id=key,
            start=row['started_at_utc'],end=row['ended_at_utc'],start_id=row['start_station_raw'],end_id=row['end_station_raw'],
            start_id_status=identity('start'),end_id_status=identity('end'),identity_status=status,
            start_time_status=row['start_time_status'],end_time_status=row['end_time_status'],
            raw_start=row['started_at_raw'],raw_end=row['ended_at_raw'],quality_flags=tuple(row['reason_codes']),
            provenance={k:row[k] for k in ('record_index','source_month','source_zip_sha256','source_member',
                'source_member_sha256','source_row_number')}))
    return trips


def publish_cache(work,scenario,trips,source,reconciliation,meter):
    work=Path(work);manifest=work/'event_cache_manifest.json'
    if manifest.exists():raise ValueError('immutable cache already published')
    admission=admit_trips(scenario,trips,source)
    if reconciliation['source_rows']!=reconciliation['outside_scope_rows']+len(trips):
        raise ValueError('disposition source reconciliation differs')
    values=dict(scenario=scenario.payload(),source=source.payload(),trips=[t.payload() for t in trips],
        reconciliation={**reconciliation,'scoped_dispositions':admission.report,
            'source_disposition_counts':dict(Counter(d['disposition'] for d in admission.dispositions),
                OUTSIDE_SELECTED_SCOPE=reconciliation['outside_scope_rows'])},
        admission=admission.payload())
    outputs={}
    for name,value in values.items():
        path=work/(name+'.json')
        if path.exists():raise ValueError('existing cache candidate must be recovered explicitly')
        save_json(path,value);meter.reserve('authentication_bytes',path.stat().st_size);outputs[name]=pin(path,meter.check)
    save_json(manifest,dict(status='ACCEPTED_EVENT_CACHE_RESEARCH_SCOPE',outputs=outputs,
        planning_hash=scenario.planning_hash,replay_hash=admission.replay_hash,
        scope=source.data_scope,calendar_total_coverage='NOT_VERIFIED'))
    meter.reserve('authentication_bytes',manifest.stat().st_size)
    return pin(manifest,meter.check)


def read_cache(ref,root,meter):
    manifest=json.loads(meter.authenticate(ref,root).read_text(encoding='utf-8'))
    if manifest['status']!='ACCEPTED_EVENT_CACHE_RESEARCH_SCOPE':raise ValueError('cache not accepted')
    values={name:json.loads(meter.authenticate(p,root).read_text(encoding='utf-8')) for name,p in manifest['outputs'].items()}
    s=values['scenario'];scenario=Scenario(s['scenario_id'],datetime.fromisoformat(s['origin']),
        datetime.fromisoformat(s['end']),s['capacities'],s['initial_stock'],s['seed'],s['tie_order'])
    trips=[Trip(**{**t,'start':datetime.fromisoformat(t['start']) if t['start'] else None,
        'end':datetime.fromisoformat(t['end']) if t['end'] else None}) for t in values['trips']]
    source=values['source'];source=ReplaySource(source['collection_hash'],source['identity_generation_hash'],source['data_scope'],tuple(source.get('source_months',())))
    admission=admit_trips(scenario,trips,source)
    if (admission.replay_hash!=manifest['replay_hash'] or scenario.planning_hash!=manifest['planning_hash']
            or admission.payload()!=values['admission']):raise ValueError('cached event projection differs')
    return dict(scenario=scenario,trips=tuple(trips),admission=admission,reconciliation=values['reconciliation'])
