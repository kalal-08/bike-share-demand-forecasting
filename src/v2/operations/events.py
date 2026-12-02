"""Bounded linked-trip admission; endpoint forecasting eligibility is insufficient."""

from collections import Counter
from dataclasses import dataclass
from itertools import islice

from src.v2.contracts.scenario import Scenario,Trip,ReplaySource,identifier,POLICY
from src.v2.data.station_hour import contract_hash


@dataclass(frozen=True)
class Event:
    timestamp:object
    kind:str
    node:str
    occurrence_id:str
    ride_key:str
    region:str

    @property
    def event_id(self):return self.occurrence_id+':'+self.kind

    def order_key(self,scenario):
        first='RETURN' if scenario.tie_order=='RETURNS_FIRST' else 'DEPARTURE'
        return (self.timestamp.isoformat(),0 if self.kind==first else 1,self.ride_key,self.event_id)

    def payload(self):
        return dict(timestamp_utc=self.timestamp.isoformat(),kind=self.kind,node=self.node,
            occurrence_id=self.occurrence_id,ride_key=self.ride_key,region=self.region,event_id=self.event_id)


@dataclass(frozen=True)
class Admission:
    planning_hash:str
    source:ReplaySource
    trips:tuple
    events:tuple
    dispositions:tuple

    def payload(self):
        return dict(planning_hash=self.planning_hash,source=self.source.payload(),policy=POLICY,
            trips=[t.payload() for t in self.trips],events=[e.payload() for e in self.events],
            dispositions=list(self.dispositions),report=self.report)

    @property
    def replay_hash(self):return contract_hash(self.payload())

    @property
    def report(self):
        reasons=Counter(x['disposition'] for x in self.dispositions)
        denominator=sum(x['otherwise_arrival'] for x in self.dispositions)
        excluded=sum(x['ongoing_arrival'] for x in self.dispositions)
        rejected=[x for x in self.dispositions if not x['disposition'].startswith('ELIGIBLE_')]
        return dict(considered_trips=len(self.dispositions),eligible_trips=len(self.trips),
            exclusions=dict(sorted(reasons.items())),otherwise_eligible_arrivals=denominator,
            ongoing_excluded_arrivals=excluded,ongoing_arrival_exclusion_rate=excluded/denominator if denominator else None,
            unresolved_time_records=sum(x['unresolved_time'] for x in self.dispositions),
            excluded_directional_endpoints={d:sum(x[d] for x in rejected) for d in ('departures','arrivals')},
            calendar_total_coverage='NOT_VERIFIED',physical_identity='NOT_VERIFIED')


def admit_trips(scenario,trips,source,*,max_trips=20000):
    """Consume preclassified linked records; never infer outside nodes or UTC offsets."""
    if not isinstance(scenario,Scenario) or not isinstance(source,ReplaySource):raise ValueError('typed planning/source inputs required')
    if type(max_trips) is not int or not 0<max_trips<=20000:raise ValueError('invalid trip limit')
    rows=list(islice(trips,max_trips+1))
    if len(rows)>max_trips:raise ValueError('trip limit exceeded')
    seen=set();rides=set();accepted=[];events=[];ledger=[];nodes=set(scenario.capacities)
    for t in rows:
        if not isinstance(t,Trip):raise ValueError('typed linked trip required')
        if source.data_scope=='SOURCE_MONTH_SUBSET_V1' and t.provenance.get('source_month') not in source.source_months:
            raise ValueError('linked trip outside pinned source scope')
        if t.occurrence_id in seen:raise ValueError('duplicate occurrence identity')
        seen.add(t.occurrence_id)
        if t.identity_status=='REPRESENTATIVE' and t.ride_id is not None:
            if t.ride_id in rides:raise ValueError('multiple representative rides')
            rides.add(t.ride_id)
        record=dict(occurrence_id=t.occurrence_id,ride_id=t.ride_id,provenance=dict(t.provenance),
            started_at_utc=t.start.isoformat() if t.start else None,ended_at_utc=t.end.isoformat() if t.end else None,
            raw_start=t.raw_start,raw_end=t.raw_end,identity_status=t.identity_status,
            start_id=t.start_id,end_id=t.end_id,quality_flags=list(t.quality_flags),
            start_time_status=t.start_time_status,end_time_status=t.end_time_status,
            start_id_status=t.start_id_status,end_id_status=t.end_id_status,
            otherwise_arrival=False,ongoing_arrival=False,unresolved_time=False,
            departures=bool(t.start is not None and t.start_id in nodes and scenario.origin<=t.start<scenario.end),
            arrivals=bool(t.end is not None and t.end_id in nodes and scenario.origin<=t.end<scenario.end))
        reason=None
        if t.identity_status not in ('REPRESENTATIVE','OCCURRENCE_ONLY'):
            reason='IDENTITY_'+t.identity_status
        elif t.identity_status=='REPRESENTATIVE' and t.ride_id is None:
            reason='MISSING_RIDE_ID_DECISION'
        elif t.identity_status=='OCCURRENCE_ONLY' and t.ride_id is not None:
            reason='INCONSISTENT_OCCURRENCE_ONLY_DECISION'
        elif (t.start is None or t.end is None or t.start_time_status!='UNAMBIGUOUS' or t.end_time_status!='UNAMBIGUOUS'):
            reason='UNRESOLVED_TIME';record['unresolved_time']=True
        elif (not identifier(t.start_id) or not identifier(t.end_id)
                or t.start_id_status!='SUPPORTED_RECORDED_ID' or t.end_id_status!='SUPPORTED_RECORDED_ID'):
            reason='UNRESOLVED_ENDPOINT'
        elif t.end<=t.start:reason='NONPOSITIVE_DURATION'
        elif t.start_id not in nodes and t.end_id not in nodes:reason='OUTSIDE_REGION'
        elif t.start<scenario.origin and t.end==scenario.origin:reason='UNINITIALIZED_ORIGIN_RETURN'
        else:
            record['otherwise_arrival']=record['arrivals']
            if t.start<scenario.origin<t.end:
                reason='PRE_ORIGIN_UNDERWAY';record['ongoing_arrival']=record['arrivals']
            else:
                region='INTERNAL' if t.start_id in nodes and t.end_id in nodes else 'OUTFLOW' if t.start_id in nodes else 'INFLOW'
                offered=[];ride_key=t.ride_id or 'occurrence:'+t.occurrence_id
                if t.start_id in nodes and scenario.origin<=t.start<scenario.end:
                    offered.append(Event(t.start,'DEPARTURE',t.start_id,t.occurrence_id,ride_key,region))
                if t.end_id in nodes and scenario.origin<=t.end<scenario.end:
                    offered.append(Event(t.end,'RETURN',t.end_id,t.occurrence_id,ride_key,region))
                if offered:
                    reason='ELIGIBLE_'+region;accepted.append(t);events.extend(offered)
                else:reason='OUTSIDE_WINDOW'
        record['disposition']=reason;ledger.append(record)
    events.sort(key=lambda e:e.order_key(scenario))
    return Admission(scenario.planning_hash,source,tuple(sorted(accepted,key=lambda t:t.occurrence_id)),
        tuple(events),tuple(sorted(ledger,key=lambda x:x['occurrence_id'])))
