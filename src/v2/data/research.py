"""Explicit snapshot-recorded-ID targets; never manufacture physical station validity."""

from collections import Counter, defaultdict
from datetime import timedelta
import re

from src.v2.data.station_history import utc_instant
from src.v2.data.station_hour import contract_hash, DIRECTIONS
from src.v2.data.reconcile import endpoint_rows

TARGET='SOURCE_SNAPSHOT_RECORDED_IDS_V1'
QUALITY='RESEARCH_ENDPOINT_QUALITY_V1'
HOUR=timedelta(hours=1)
KNOWN_REASONS={'INVALID_DURATION','BAD_START_COORDINATES','BAD_END_COORDINATES'} | {
    side+'_'+reason for side in ('START','END') for reason in (
        'MISSING_STATION_ID','INVALID_STATION_ID','AMBIGUOUS_LOCAL_DST',
        'NONEXISTENT_LOCAL_TIME','MISSING_OR_INVALID_TIME')}


def source_id(raw):
    if raw is None or isinstance(raw,str) and not raw.strip():return 'MISSING_STATION_ID'
    if not isinstance(raw,str) or any(ord(c)<32 for c in raw):return 'INVALID_STATION_ID'
    return 'SOURCE_REPORTED_ID'


def source_scope(collection_hash, sources, windows):
    if not re.fullmatch('[0-9a-f]{64}',collection_hash):raise ValueError('invalid correction vintage')
    value=dict(target_definition_version=TARGET,correction_vintage_hash=collection_hash,
        selected_sources=sources,windows=windows,quality_version=QUALITY,
        source_availability_basis='RETROSPECTIVE_HISTORICAL_OBSERVATIONS')
    return dict(value,source_scope_hash=contract_hash(value))


def in_pilot_scope(row, ids, windows):
    """Filter before lookup, retaining unknown-time target IDs and unassigned quality."""
    for side,field in (('start','started_at'),('end','ended_at')):
        raw=row[side+'_station_raw'];instant=row[field+'_utc']
        relevant=raw in ids or source_id(raw)!='SOURCE_REPORTED_ID'
        if relevant and (instant is None or any(start<=instant<end for start,end in windows)):
            return True
    return False


class ResearchHours:
    def __init__(self, scope, ids, windows, ledger_sink, *, max_cells):
        self.scope=scope;self.ids=frozenset(ids);self.sink=ledger_sink
        self.cells={};self.denominators=Counter();self.outcomes=Counter();self.previous=None
        for start,end in windows:
            utc_instant(start);utc_instant(end)
            if start>=end or any(t.minute or t.second or t.microsecond for t in (start,end)):
                raise ValueError('research window must contain complete UTC hours')
            hours=int((end-start)/HOUR)
            if len(self.cells)+len(self.ids)*2*hours>max_cells:raise ValueError('research cell bound')
            for number in range(hours):
                for station in self.ids:
                    for direction in DIRECTIONS:
                        key=(station,direction,start+number*HOUR)
                        if key in self.cells:raise ValueError('overlapping research windows')
                        self.cells[key]=[0,set()]

    def consume(self,event):
        direction=event['direction'];instant=event['instant_utc'];raw=event['raw_station_id']
        order=(event['record_index'],DIRECTIONS.index(direction))
        if self.previous is not None and order<=self.previous:raise ValueError('research occurrence order')
        self.previous=order;self.denominators[direction]+=1
        if instant is not None:utc_instant(instant)
        candidates=tuple(utc_instant(t) for t in event.get('candidates_utc',()))
        bucket=instant.replace(minute=0,second=0,microsecond=0) if instant else None
        key=(raw,direction,bucket);outcome=event['row_outcome'];reasons=set(event.get('reason_codes',()))
        identity=event.get('identity_status')
        identity=identity if identity in {'MISSING_STATION_ID','INVALID_STATION_ID'} else source_id(raw)
        mask=None
        if outcome=='EXACT_DUPLICATE':pass
        elif outcome=='CONFLICTING_RIDE_ID':mask=outcome
        elif 'INVALID_DURATION' in reasons:outcome='INVALID_DURATION'
        elif identity!='SOURCE_REPORTED_ID':outcome=identity
        elif outcome=='MISSING_RIDE_ID':outcome='UNRESOLVED_RIDE_ID';mask=outcome
        elif outcome not in {'CANONICAL','QUARANTINED'} or reasons-KNOWN_REASONS or outcome=='QUARANTINED' and not reasons:
            outcome='UNSUPPORTED_QUALITY';mask=outcome
        elif instant is None:outcome='TEMPORAL_UNCERTAINTY';mask=outcome
        elif key not in self.cells:outcome='OUTSIDE_PILOT_TARGET'
        else:outcome='COUNTED';self.cells[key][0]+=1
        if mask and raw in self.ids:
            buckets={t.replace(minute=0,second=0,microsecond=0) for t in ((instant,) if instant else candidates)}
            for cell,(_,flags) in self.cells.items():
                if cell[:2]==(raw,direction) and (not buckets or cell[2] in buckets):flags.add(mask)
        self.outcomes[direction,outcome]+=1
        self.sink(dict(event,research_outcome=outcome,source_identity_status=identity,
            unknown_time=instant is None,scope_denominator='SCOPED_PHYSICAL_OCCURRENCE_ENDPOINTS',
            target_definition_version=TARGET,replay_eligible=False))

    def finish(self,source_complete):
        rows=[]
        for (station,direction,bucket),(count,reasons) in sorted(self.cells.items()):
            eligible=bool(source_complete) and not reasons
            rows.append(dict(source_station_id=station,direction=direction,bucket_start_utc=bucket,
                bucket_end_utc=bucket+HOUR,snapshot_recorded_endpoint_count=count if eligible else None,
                diagnostic_known_count=count,completed_trip_count=None,research_eligible=eligible,
                target_definition_version=TARGET,quality_reasons=sorted(reasons),
                source_completeness='SOURCE_SNAPSHOT_COMPLETE' if source_complete else 'SOURCE_INCOMPLETE',
                calendar_window_complete='NOT_VERIFIED',historical_station_validity='NOT_VERIFIED',
                station_service_state='STATION_SERVICE_UNKNOWN',provider_timezone_verified=False,
                source_scope_hash=self.scope['source_scope_hash'],
                correction_vintage_hash=self.scope['correction_vintage_hash']))
        assert all(sum(n for (d,_),n in self.outcomes.items() if d==direction)==total
            for direction,total in self.denominators.items())
        return dict(rows=rows,denominators=dict(self.denominators),quality_counts=[
            dict(direction=d,outcome=o,count=n) for (d,o),n in sorted(self.outcomes.items())],
            pending_decisions=[],target_definition_version=TARGET,scope=self.scope)


def freeze_training_cohort(raw_rows, *, training_months, start, cutoff, training_scope_hash,
                           min_activity=1000,min_coverage=.95,max_rows,max_cells=100000):
    """Training projection precedes training-only dedup; final/global outcomes are ignored.

    This bounded producer proves the cohort rule on fixtures. Authentic full-training
    execution requires a separate grant and a bounded training-only reconciliation plan.
    """
    projected=defaultdict(list);ids=set()
    for number,row in enumerate(raw_rows,1):
        if number>max_rows:raise ValueError('training source bound')
        if row['source_month'] not in training_months:continue
        clean=dict(row,row_outcome=row['row_status'] if row['ride_id_dedup_key'] is not None else 'MISSING_RIDE_ID')
        for event in endpoint_rows(clean):
            instant=event['instant_utc'];candidates=event.get('candidates_utc',())
            if instant is not None and not start<=instant<cutoff:continue
            if instant is None and candidates and not any(start<=t<cutoff for t in candidates):continue
            raw=event['raw_station_id']
            if source_id(raw)=='SOURCE_REPORTED_ID':ids.add(raw)
            signature=contract_hash(dict(station=raw,instant=instant,candidates=candidates,
                invalid_duration='INVALID_DURATION' in event['reason_codes'],time_status=event['time_status']))
            key=(row['ride_id_dedup_key'] or ('missing',row['record_index']),event['direction'])
            projected[key].append((signature,event))
    selected=[]
    for records in projected.values():
        conflict=len({signature for signature,_ in records})>1
        for index,(_,event) in enumerate(sorted(records,key=lambda item:item[1]['record_index'])):
            status='CONFLICTING_RIDE_ID' if conflict else 'EXACT_DUPLICATE' if index else event['row_outcome']
            selected.append(dict(event,row_outcome=status))
    vintage=contract_hash([dict(signature=signature,provenance=(event['source_manifest_id'],event['source_member'],event['source_row_number'],event['direction']))
        for records in projected.values() for signature,event in records])
    scope=source_scope(vintage,[dict(training_scope_hash=training_scope_hash)],[(start,cutoff)])
    aggregator=ResearchHours(scope,ids,[(start,cutoff)],lambda event:None,max_cells=max_cells)
    for event in sorted(selected,key=lambda e:(e['record_index'],DIRECTIONS.index(e['direction']))):aggregator.consume(event)
    hours=aggregator.finish(True)['rows'];stats={}
    for station in ids:
        directional=[]
        for direction in DIRECTIONS:
            cells=[r for r in hours if r['source_station_id']==station and r['direction']==direction]
            directional.append((sum(bool(r['research_eligible']) for r in cells)/len(cells),
                sum(r['snapshot_recorded_endpoint_count'] or 0 for r in cells)))
        stats[station]=directional
    chosen=[station for station in ids if all(fraction>=min_coverage and activity>=min_activity
        for fraction,activity in stats[station])]
    chosen=sorted(chosen,key=lambda station:(-min(n for _,n in stats[station]),station))[:100]
    value=dict(source_station_ids=chosen,training_summary={k:stats[k] for k in sorted(stats)},
        training_scope_hash=training_scope_hash,training_correction_vintage_hash=vintage,
        start=start,cutoff=cutoff,min_activity=min_activity,min_coverage=min_coverage,
        cohort_selection_measure='TRAINING_LOCAL_ENDPOINT_ACTIVITY',
        source_availability_basis='RETROSPECTIVE_HISTORICAL_OBSERVATIONS')
    return dict(value,cohort_hash=contract_hash(value))
