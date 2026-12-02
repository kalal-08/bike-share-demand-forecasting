from copy import deepcopy
from dataclasses import replace

import pytest

from test_optimizer import inputs as legacy_inputs
from src.v2.contracts.optimization import OptimizationPolicy, PlanningInputs
from src.v2.operations.heuristic import no_move, heuristic
from src.v2.operations.zone_policy import (
    VERSION, zone_inputs, freeze_reference, solve_zone, validate_zone,
    freeze_zone_plans, read_zone_plans, load_planning, load_candidates, assess_outcomes,
    planning_graph, evaluate_zone,
    freeze_zone_collection, load_phase_c_candidates,
)


def inputs(**kwargs):
    p=legacy_inputs(**kwargs)
    return zone_inputs(p.scenario,p.departures,p.arrivals,p.policy.arc_costs,p.policy.move_budget,p.forecast_hash,
                       solver_limit_s=.25)


def test_joint_optimizer_reference_and_objective_priority():
    p=inputs(cost=1000,budget=2)
    reference=freeze_reference(p,no_move(p))
    result=solve_zone(p,reference)
    assert result['native_status']=='OPTIMAL'
    assert result['transfers']==[dict(source='A',destination='B',bikes=2)]
    assert result['objective']['total']==2000
    assert validate_zone(p,reference,result)['status']=='PASS_ZONE_SURROGATE_PROTECTION'
    assert 10001>10*1000


@pytest.mark.parametrize('damage',['budget','cost','weight','version'])
def test_objective_domain_refuses_unapproved_bounds(damage):
    p=inputs()
    changes={'budget':dict(move_budget=11),'cost':dict(arc_costs=(('A','B',1001),)),
             'weight':dict(shortage_weight=10000),'version':dict(version='old')}
    bad=replace(p,policy=replace(p.policy,**changes[damage]))
    with pytest.raises(ValueError,match='zone policy'):
        freeze_reference(bad,dict())


@pytest.mark.parametrize('status',['FEASIBLE','UNKNOWN','INFEASIBLE','MODEL_INVALID'])
def test_reference_requires_optimal_and_no_replacement_solve(status):
    p=inputs()
    with pytest.raises(ValueError,match='OPTIMAL'):
        freeze_reference(p,dict(native_status=status))


def test_both_station_totals_protect_donor_and_overflow():
    p=inputs(stock={'A':1,'B':0},departures={'A':(1,)+(0,)*23,'B':(2,)+(0,)*23})
    ref=freeze_reference(p,no_move(p));r=solve_zone(p,ref)
    assert r['transfers']==[]  # Giving A's only bike away would worsen A.
    validate_zone(p,ref,r)
    p=inputs(stock={'A':3,'B':0},capacity={'A':4,'B':1},
        departures={'A':(0,)*24,'B':(2,)+(0,)*23},arrivals={'A':(0,)*24,'B':(0,1)+(0,)*22})
    ref=freeze_reference(p,no_move(p));r=solve_zone(p,ref)
    assert validate_zone(p,ref,r)['station_totals']['B']['overflow']==0


def test_multiple_receivers_share_initial_stock_and_budget():
    p=inputs();s=replace(p.scenario,capacities={'C':2,'B':2,'A':2},initial_stock={'C':0,'B':0,'A':2})
    p=zone_inputs(s,{n:((2,)+(0,)*23 if n!='A' else (0,)*24) for n in s.capacities},
                  {n:(0,)*24 for n in s.capacities},(('A','C',1),('A','B',1)),2,'a'*64,solver_limit_s=.25)
    ref=freeze_reference(p,no_move(p));r=solve_zone(p,ref)
    assert sum(t['bikes'] for t in r['transfers'])==2
    assert list(p.scenario.capacities)==['A','B','C']
    assert sum(r['post_stock'].values())==2
    validate_zone(p,ref,r)


def test_reference_and_result_tampering_fail_independent_checks():
    p=inputs();ref=freeze_reference(p,no_move(p));r=solve_zone(p,ref)
    bad=deepcopy(ref);bad['station_totals']['A']['shortage']+=1
    with pytest.raises(ValueError,match='reference'):
        solve_zone(p,bad)
    for key in ('objective','hourly','post_stock'):
        bad=deepcopy(r)
        if key=='objective':bad[key]['total']+=1
        elif key=='hourly':bad[key][0]['stock']+=1
        else:bad[key]['A']+=1
        with pytest.raises(ValueError):validate_zone(p,ref,bad)


def test_legacy_heuristic_is_unchanged_and_new_policy_version_is_explicit():
    p=legacy_inputs(cost=101)
    assert heuristic(p)['transfers']==[]
    p=inputs(cost=101)
    assert p.policy.version==VERSION
    assert heuristic(p)['policy_id']=='HEURISTIC'
    assert heuristic(p)['heuristic_rule']=='MAX_CUMULATIVE_DEPARTURE_PRESSURE_CHEAPEST_ARC_V1'


def test_unresolved_optimized_status_is_retained_without_invented_plan(monkeypatch):
    import src.v2.operations.zone_policy as zone
    p=inputs();ref=freeze_reference(p,no_move(p))
    monkeypatch.setattr(zone,'solve',lambda *a,**k:dict(native_status='UNKNOWN',has_incumbent=False,transfers=None))
    r=solve_zone(p,ref)
    assert r['transfers'] is None
    with pytest.raises(ValueError):validate_zone(p,ref,r)


def test_checkpoint_cache_reuses_three_solves_and_refuses_partial_restart(tmp_path,monkeypatch):
    import src.v2.operations.zone_policy as zone
    p=inputs();ref=freeze_zone_plans(tmp_path/'complete',p)
    monkeypatch.setattr(zone,'solve',lambda *a,**k:(_ for _ in ()).throw(AssertionError('duplicate solve')))
    assert freeze_zone_plans(tmp_path/'complete',p)==ref
    assert len(read_zone_plans(ref,tmp_path,p)['plans'])==3
    partial=tmp_path/'partial';partial.mkdir();(partial/'intent.json').write_text('{}')
    with pytest.raises(ValueError,match='unfinished'):
        freeze_zone_plans(partial,p)


def test_synthetic_forecast_loader_rejects_evaluation_fields_and_missing_leads(tmp_path):
    import hashlib,json
    from scripts.stage7_zone_synthetic import SyntheticMeter
    from src.v2.data.station_hour import contract_hash
    p=inputs()
    rows=[]
    for n in p.scenario.capacities:
        for d in ('departures','arrivals'):
            for h in range(1,25):
                from datetime import timedelta
                o=p.scenario.origin
                rows.append(dict(source_station_id=n,direction=d,origin_utc=o.isoformat(),lead=h,
                    target_start=(o+timedelta(hours=h-1)).isoformat(),target_end=(o+timedelta(hours=h)).isoformat(),
                    point=1,status='AVAILABLE',fit_cutoff_utc=o.isoformat(),feature_eligible=True,
                    max_feature_bucket_end=o.isoformat(),lower=0,upper=2,calibration_n=1000,nominal_coverage=.8))
    class Meter:
        auth={'scope':'SYNTHETIC_FIXTURE_ONLY'}
        work=tmp_path
        def reserve(self,*a):pass
        def authenticate(self,ref,root):return tmp_path/'planning.json'
    def write(values):
        path=tmp_path/'planning.json';path.write_text(json.dumps(values))
        return dict(path=str(path),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    ref=write(rows)
    result=load_planning(ref,tmp_path,Meter(),p.scenario,p.policy,
        model_available_at=p.scenario.origin,calibration_available_at=p.scenario.origin)
    assert len(result.departures)==2
    rows[0]['observed']=99
    with pytest.raises(ValueError,match='evaluation'):
        load_planning(write(rows),tmp_path,Meter(),p.scenario,p.policy,
            model_available_at=p.scenario.origin,calibration_available_at=p.scenario.origin)
    with pytest.raises(ValueError,match='TRAJECTORY'):
        load_planning(write(rows[1:]),tmp_path,Meter(),p.scenario,p.policy,
            model_available_at=p.scenario.origin,calibration_available_at=p.scenario.origin)


def test_retrospective_evaluator_requires_matched_populations_and_both_outcomes():
    a={'A':dict(rejected_departures=2,full_dock_returns=1,offered_departures=5,offered_returns=5,attempted_returns=5,suppressed_returns=0)}
    b=deepcopy(a);b['A']['full_dock_returns']=0
    conditions=dict(planning_hash='a',offered_population_hash='b',source_hash='c',window='same')
    assert assess_outcomes(a,b,conditions,conditions,expected_nodes=['A'])['qualifies']
    b['A']['rejected_departures']=3
    assert assess_outcomes(a,b,conditions,conditions,expected_nodes=['A'])['message']=='This tested move fails the no-worsening criterion.'
    with pytest.raises(ValueError,match='conditions'):
        assess_outcomes(a,b,conditions,{**conditions,'window':'different'},expected_nodes=['A'])
    with pytest.raises(ValueError,match='populations'):
        assess_outcomes(a,{},conditions,conditions,expected_nodes=['A'])
    with pytest.raises(ValueError,match='populations'):
        assess_outcomes(a,b,conditions,conditions,expected_nodes=['A','B'])


def test_overflow_improvement_cannot_be_bought_by_overflow_at_another_station():
    p=inputs(stock={'A':2,'B':0},capacity={'A':2,'B':2},budget=2,
        departures={'A':(0,)*24,'B':(0,2)+(0,)*22},arrivals={'A':(2,)+(0,)*23,'B':(2,)+(0,)*23})
    ref=freeze_reference(p,no_move(p));r=solve_zone(p,ref)
    assert ref['station_totals']['A']['overflow']==2
    assert ref['station_totals']['B']['overflow']==0
    assert r['transfers']==[]
    validate_zone(p,ref,r)


def test_graph_order_and_positive_meter_rounding_are_stable():
    points={'B':[40.000001,-74],'A':[40,-74]}
    first=planning_graph(points)
    assert first['arcs']==[('A','B',1),('B','A',1)]
    assert planning_graph(dict(reversed(list(points.items()))))==first
    with pytest.raises(ValueError,match='connected'):
        planning_graph({'A':[40,-74],'B':[41,-74]})


def test_synthetic_candidate_loader_retains_all_rows_and_refuses_count_mismatch(tmp_path):
    import hashlib
    import pyarrow.parquet as pq
    from test_stage7_zone_profile import row,fixture
    path=tmp_path/'candidates.parquet';fixture(path,[row(1),row(2, start='outside')])
    class Meter:
        auth={'scope':'SYNTHETIC_FIXTURE_ONLY'}
        work=tmp_path
        def reserve(self,*args):pass
        def authenticate(self,ref,root):return path
    ref=dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
    assert len(load_candidates(ref,tmp_path,Meter(),expected_rows=2))==2
    with pytest.raises(ValueError,match='metadata'):
        load_candidates(ref,tmp_path,Meter(),expected_rows=1)


def test_complete_synthetic_planning_admission_replay_and_cached_recovery(tmp_path):
    from test_simulation import scenario,canonical_trips,SOURCE
    s=scenario()
    p=zone_inputs(s,{n:(0,)*24 for n in s.capacities},{n:(0,)*24 for n in s.capacities},
        (('A','B',1),('B','A',1)),2,'a'*64,solver_limit_s=.25)
    ref=freeze_zone_plans(tmp_path/'plans',p);frozen=read_zone_plans(ref,tmp_path,p)
    result=evaluate_zone(p,frozen,canonical_trips(),SOURCE)
    assert not result['retrospective_no_worsening']['OPTIMIZED']['qualifies']
    assert result['policies']['NO_MOVE']['result']['summary']['suppressed_returns']==1
    cached=evaluate_zone(p,frozen,canonical_trips(),SOURCE,completed=result['policies'],
        before_replay=lambda *a:(_ for _ in ()).throw(AssertionError('repeated replay')))
    assert cached==result


def test_interrupted_native_plan_leaves_checkpoint_and_refuses_restart(tmp_path,monkeypatch):
    import src.v2.operations.zone_policy as zone
    p=inputs()
    monkeypatch.setattr(zone,'no_move',lambda *a:(_ for _ in ()).throw(OSError('synthetic interruption')))
    with pytest.raises(OSError):freeze_zone_plans(tmp_path/'partial',p)
    assert (tmp_path/'partial/NO_MOVE_intent.json').exists()
    assert (tmp_path/'partial/writer.lock').exists()
    with pytest.raises(ValueError,match='unfinished'):freeze_zone_plans(tmp_path/'partial',p)


def test_unexpected_forecast_station_is_not_silently_dropped():
    p=inputs()
    with pytest.raises(ValueError,match='population'):
        zone_inputs(p.scenario,{**p.departures,'outside':(0,)*24},p.arrivals,p.policy.arc_costs,2,p.forecast_hash)


def test_three_case_freeze_barrier_precedes_candidate_access(tmp_path):
    import hashlib
    from test_stage7_zone_profile import row,fixture
    from test_simulation import canonical_trips,SOURCE
    cases=[]
    for index in range(3):
        p=inputs();cases.append(replace(p,scenario=replace(p.scenario,scenario_id=f'fixed_{index}')))
    path=tmp_path/'candidates.parquet';fixture(path,[row(1),row(2)])
    ref=dict(path=str(path),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    class Meter:
        work=tmp_path
        auth={'scope':'SYNTHETIC_FIXTURE_ONLY'}
        calls=[]
        def reserve(self,*a):pass
        def authenticate(self,pin,root):self.calls.append('candidate-open');return path
    meter=Meter()
    with pytest.raises(FileNotFoundError):
        load_phase_c_candidates(ref,tmp_path,meter,collection=dict(path=str(tmp_path/'absent.json')),
            cases=cases,expected_rows=2)
    assert meter.calls==[]
    collection=freeze_zone_collection(tmp_path/'all_plans',cases)
    assert len(load_phase_c_candidates(ref,tmp_path,meter,collection=collection,cases=cases,expected_rows=2))==2
    import json
    state=json.loads((tmp_path/'all_plans/manifest.json').read_text())
    frozen=read_zone_plans(state['plans'][0],tmp_path,cases[0])
    evaluated=evaluate_zone(cases[0],frozen,canonical_trips(),SOURCE)
    cached=evaluate_zone(cases[0],frozen,canonical_trips(),SOURCE,completed=evaluated['policies'],
        before_replay=lambda *a:(_ for _ in ()).throw(AssertionError('duplicate replay')))
    assert cached==evaluated
