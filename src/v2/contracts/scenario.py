"""Frozen synthetic planning state, distinct from evaluation-only trip provenance."""

from dataclasses import dataclass,field
from datetime import datetime,timedelta
from types import MappingProxyType
import re

from src.v2.data.station_history import utc_instant
from src.v2.data.station_hour import contract_hash

POLICY='DIVERSION_RECORDED_ID_REPLAY_V1'


def identifier(value):
    return isinstance(value,str) and bool(value.strip()) and not any(ord(c)<32 for c in value)


@dataclass(frozen=True)
class Scenario:
    scenario_id:str
    origin:datetime
    end:datetime
    capacities:dict
    initial_stock:dict
    seed:int
    tie_order:str='RETURNS_FIRST'

    def __post_init__(self):
        utc_instant(self.origin);utc_instant(self.end)
        if (not identifier(self.scenario_id) or not timedelta(0)<self.end-self.origin<=timedelta(hours=24)
                or type(self.seed) is not int or self.tie_order not in {'RETURNS_FIRST','DEPARTURES_FIRST'}):
            raise ValueError('invalid scenario time, seed or tie order')
        if (not 0<len(self.capacities)<=100 or set(self.capacities)!=set(self.initial_stock)
                or any(not identifier(n) or type(k) is not int or k<0 for n,k in self.capacities.items())
                or any(type(v) is not int or not 0<=v<=self.capacities[n] for n,v in self.initial_stock.items())):
            raise ValueError('invalid integer stock/capacity or node population')
        object.__setattr__(self,'capacities',MappingProxyType(dict(self.capacities)))
        object.__setattr__(self,'initial_stock',MappingProxyType(dict(self.initial_stock)))

    def payload(self):
        return dict(scenario_id=self.scenario_id,origin=self.origin.isoformat(),end=self.end.isoformat(),
            capacities=dict(self.capacities),initial_stock=dict(self.initial_stock),seed=self.seed,
            tie_order=self.tie_order,policy=POLICY,inventory_basis='SYNTHETIC',
            node_basis='RECORDED_SOURCE_IDS_NOT_VERIFIED_PHYSICAL_STATIONS')

    @property
    def planning_hash(self):
        return contract_hash(self.payload())


@dataclass(frozen=True)
class ReplaySource:
    collection_hash:str
    identity_generation_hash:str
    data_scope:str='SYNTHETIC_FIXTURE_ONLY'
    source_months:tuple=()

    def __post_init__(self):
        if self.data_scope not in ('SYNTHETIC_FIXTURE_ONLY','FEBRUARY_SOURCE_ONLY','SOURCE_MONTH_SUBSET_V1'):
            raise ValueError('unsupported replay source scope')
        months=tuple(self.source_months)
        if self.data_scope=='SOURCE_MONTH_SUBSET_V1':
            if (not months or len(months)>24 or len(set(months))!=len(months)
                    or any(not isinstance(m,str) or not re.fullmatch(r'\d{4}-\d{2}',m)
                        or not '2024-10'<=m<='2026-09' or not 1<=int(m[-2:])<=12 for m in months)):
                raise ValueError('explicit source months required')
        elif months:raise ValueError('legacy source scope must not be redefined')
        object.__setattr__(self,'source_months',tuple(sorted(months)))
        if any(not isinstance(x,str) or not re.fullmatch('[0-9a-f]{64}',x)
               for x in (self.collection_hash,self.identity_generation_hash)):
            raise ValueError('pinned source and identity hashes required')

    def payload(self):
        value=dict(collection_hash=self.collection_hash,identity_generation_hash=self.identity_generation_hash,
            data_scope=self.data_scope,
            target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',timestamp_policy='NY_WALL_PROVISIONAL_V1',
            timezone_basis='OWNER_APPROVED_PROVISIONAL',availability='RETROSPECTIVE_HISTORICAL_OBSERVATIONS')
        if self.data_scope=='SOURCE_MONTH_SUBSET_V1':value['source_months']=list(self.source_months)
        return value


@dataclass(frozen=True)
class Trip:
    occurrence_id:str
    ride_id:str|None
    start:datetime|None
    end:datetime|None
    start_id:str|None
    end_id:str|None
    start_id_status:str
    end_id_status:str
    identity_status:str
    start_time_status:str
    end_time_status:str
    raw_start:str=''
    raw_end:str=''
    quality_flags:tuple=()
    provenance:dict=field(default_factory=dict)

    def __post_init__(self):
        if not identifier(self.occurrence_id) or self.ride_id is not None and not identifier(self.ride_id):
            raise ValueError('stable occurrence and optional ride identity required')
        for value in (self.start,self.end):
            if value is not None:utc_instant(value)
        if any(not isinstance(x,str) for x in (self.start_id_status,self.end_id_status,
                self.identity_status,self.start_time_status,self.end_time_status,self.raw_start,self.raw_end)):
            raise ValueError('explicit source eligibility statuses required')
        if any(not isinstance(v,str) for v in self.quality_flags):raise ValueError('invalid quality flags')
        if any(not identifier(k) or type(v) not in (str,int) for k,v in self.provenance.items()):
            raise ValueError('scalar provenance required')
        object.__setattr__(self,'quality_flags',tuple(self.quality_flags))
        object.__setattr__(self,'provenance',MappingProxyType(dict(self.provenance)))

    def payload(self):
        return {**{k:getattr(self,k) for k in self.__dataclass_fields__ if k not in ('start','end','provenance','quality_flags')},
            'quality_flags':list(self.quality_flags),
            'start':self.start.isoformat() if self.start else None,'end':self.end.isoformat() if self.end else None,
            'provenance':dict(self.provenance)}
