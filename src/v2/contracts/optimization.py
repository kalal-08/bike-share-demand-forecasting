"""Forecast-only instantaneous-transfer inputs; no evaluation-event fields exist here."""

from dataclasses import dataclass,asdict
from decimal import Decimal,ROUND_HALF_UP
from datetime import timedelta
import math
import re
from types import MappingProxyType

from src.v2.contracts.scenario import Scenario
from src.v2.data.station_hour import contract_hash

MAX_INTEGER=2**62-1


@dataclass(frozen=True)
class OptimizationPolicy:
    move_budget:int
    arc_costs:tuple
    cost_units:str
    shortage_weight:int=10000
    overflow_weight:int=10000
    movement_weight:int=1
    seed:int=42
    solver_limit_s:float=5
    version:str='C7_HOURLY_HALF_UP_V1'

    def __post_init__(self):
        if type(self.move_budget) is not int or not 0<=self.move_budget<=MAX_INTEGER:raise ValueError('invalid move budget')
        if any(type(v) is not int or not 0<v<=MAX_INTEGER for v in (self.shortage_weight,self.overflow_weight,self.movement_weight)):
            raise ValueError('positive integer objective weights required')
        if self.cost_units not in ('SYNTHETIC_EDGE_COST','GEODESIC_PROXY_METERS'):raise ValueError('explicit cost units required')
        if type(self.seed) is not int or not 0<=self.seed<2**31 or not 0<self.solver_limit_s<=5:
            raise ValueError('invalid bounded solver configuration')
        arcs=tuple(tuple(a) for a in self.arc_costs)
        if any(len(a)!=3 or not isinstance(a[0],str) or not isinstance(a[1],str) or a[0]==a[1]
                or type(a[2]) is not int or not 0<a[2]<=MAX_INTEGER for a in arcs):raise ValueError('invalid allowed arc')
        if len({a[:2] for a in arcs})!=len(arcs):raise ValueError('duplicate allowed arc')
        object.__setattr__(self,'arc_costs',tuple(sorted(arcs)))

    def payload(self):return asdict(self)


@dataclass(frozen=True)
class PlanningInputs:
    scenario:Scenario
    departures:dict
    arrivals:dict
    policy:OptimizationPolicy
    forecast_hash:str

    def __post_init__(self):
        if not isinstance(self.scenario,Scenario) or not isinstance(self.policy,OptimizationPolicy):raise ValueError('typed planning inputs required')
        if self.scenario.end-self.scenario.origin!=timedelta(hours=24):raise ValueError('24-hour trajectory required')
        if not isinstance(self.forecast_hash,str) or not re.fullmatch('[0-9a-f]{64}',self.forecast_hash):raise ValueError('forecast lineage required')
        nodes=set(self.scenario.capacities)
        if any(i not in nodes or j not in nodes for i,j,c in self.policy.arc_costs):raise ValueError('arc outside declared nodes')
        for field in ('departures','arrivals'):
            values=getattr(self,field)
            if set(values)!=nodes:raise ValueError('TRAJECTORY_INCOMPLETE')
            frozen={}
            for node,counts in values.items():
                if len(counts)!=24:raise ValueError('TRAJECTORY_INCOMPLETE')
                try:
                    if any(isinstance(v,bool) or not math.isfinite(v) or v<0 for v in counts):raise ValueError('invalid forecast count')
                    frozen[node]=tuple(float(v) for v in counts)
                except (TypeError,OverflowError) as exc:raise ValueError('invalid forecast count') from exc
            object.__setattr__(self,field,MappingProxyType(frozen))
        p=self.policy
        maximum=p.shortage_weight*sum(sum(v) for v in self.rounded_departures.values())
        maximum+=p.overflow_weight*sum(sum(v) for v in self.rounded_arrivals.values())
        maximum+=p.movement_weight*p.move_budget*sum(c for i,j,c in p.arc_costs)
        if maximum>MAX_INTEGER or sum(self.scenario.capacities.values())>MAX_INTEGER:raise ValueError('unsafe integer objective/domain bounds')

    @property
    def rounded_departures(self):return self._rounded(self.departures)

    @property
    def rounded_arrivals(self):return self._rounded(self.arrivals)

    @staticmethod
    def _rounded(values):
        return {n:tuple(int(Decimal(str(v)).to_integral_value(rounding=ROUND_HALF_UP)) for v in counts) for n,counts in values.items()}

    def payload(self):
        return dict(scenario=self.scenario.payload(),departures=dict(self.departures),arrivals=dict(self.arrivals),
            rounded_departures=self.rounded_departures,rounded_arrivals=self.rounded_arrivals,
            forecast_hash=self.forecast_hash,policy=self.policy.payload(),rounding='DECIMAL_HALF_UP_V1')

    @property
    def planning_hash(self):return contract_hash(self.payload())
