from dataclasses import replace
from datetime import timedelta
import copy

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.stage5_synthetic import examples
from src.v2.operations.extraction import extract_once,classify_trips,reported_coordinates
from src.v2.operations import compare
from src.v2.contracts.optimization import PlanningInputs,OptimizationPolicy
from src.v2.contracts.scenario import ReplaySource
from src.v2.data.station_hour import contract_hash
from test_simulation_extraction import row,Meter


def test_single_projection_retains_real_coordinate_pairs_only_for_display(tmp_path):
    s=examples()[0]['scenario']
    rows=[row(s,2,source_month='2026-07',start_lat=41.,start_lng=-73.,end_lat=41.1,end_lng=-73.1),
          row(s,1,source_month='2026-07',start_lat=40.,start_lng=-74.,end_lat=None,end_lng=-74.2)]
    p=tmp_path/'source.parquet';pq.write_table(pa.Table.from_pylist(rows),p)
    selected,summary=extract_once(p,s,Meter(),expected_rows=2,source_month='2026-07',with_geometry=True)
    decisions={str(i):(bytes.fromhex('a'*64),i,0,1) for i in (1,2)}
    trips=classify_trips(selected,decisions);geometry=reported_coordinates(selected,trips,s)
    assert geometry['A']['latitude']==40. and geometry['A']['longitude']==-74.
    assert geometry['B']['latitude']==41.1 and geometry['B']['longitude']==-73.1
    assert geometry['A']['record_index']==1 and geometry['A']['used_for_planning'] is False
    assert summary['geometry_columns_read'] is True
    assert reported_coordinates([],[],s)['A']['latitude'] is None


def test_policy_replay_checkpoint_recovers_without_repeating_completed_work(monkeypatch):
    s=replace(examples()[0]['scenario'],initial_stock={'A':0,'B':0})
    p=PlanningInputs(s,{n:(0,)*24 for n in s.capacities},{n:(0,)*24 for n in s.capacities},
        OptimizationPolicy(0,(),'SYNTHETIC_EDGE_COST',solver_limit_s=.25),'a'*64)
    plans={}
    for name in ['NO_MOVE','HEURISTIC','OPTIMIZED']:
        plans[name]=dict(native_status='OPTIMAL',policy_id=name,planning_hash=p.planning_hash,transfers=[],post_stock=dict(s.initial_stock),
            hourly=[dict(node=n,lead=h,stock=0,shortage=0,overflow=0) for n in s.capacities for h in range(1,25)],
            objective=dict(shortage=0,overflow=0,movement_cost=0,cost_units='SYNTHETIC_EDGE_COST',shortage_penalty=0,overflow_penalty=0,movement_penalty=0,total=0),
            plan_hash=contract_hash(dict(planning_hash=p.planning_hash,policy_id=name,transfers=[],post_stock=dict(s.initial_stock))))
    frozen=dict(planning_hash=p.planning_hash,plans=plans);source=ReplaySource('b'*64,'c'*64);calls=[];done={}
    def empty_result(s,a,**kw):
        calls.append(s.scenario_id)
        return dict(planning_hash=s.planning_hash,replay_hash=a.replay_hash,policy=s.payload()['policy'],ledger=[],final_stock=dict(s.initial_stock),transit_ids=[],external_in=0,external_out=0,
            summary=dict(offered_events=0,accepted_departures=0,rejected_departures=0,successful_returns=0,full_dock_returns=0,suppressed_returns=0,internal_diversions=0,external_returns_rejected=0,outstanding_internal_trips=0,queue_status='NOT_APPLICABLE',rental_rejection_rate=None,full_dock_return_rate=None))
    monkeypatch.setattr(compare,'replay',empty_result)
    def checkpoint(name,value):
        done[name]=value
        if name=='NO_MOVE':raise OSError('fixture stop after durable first policy')
    with pytest.raises(OSError):compare.evaluate_frozen(p,frozen,[],source,checkpoint=checkpoint)
    result=compare.evaluate_frozen(p,frozen,[],source,completed=done)
    assert len(calls)==3 and len(result['policies'])==3
    tampered=copy.deepcopy(done);tampered['NO_MOVE']['offered_population_hash']='wrong'
    with pytest.raises(ValueError):compare.evaluate_frozen(p,frozen,[],source,completed=tampered)
