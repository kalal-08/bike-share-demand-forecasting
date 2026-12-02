from dataclasses import replace
from itertools import product
import copy

import pytest
from ortools.sat.python import cp_model

from scripts.stage5_synthetic import examples
from src.v2.contracts.optimization import PlanningInputs,OptimizationPolicy
from src.v2.operations.optimizer import solve,status_info
from src.v2.operations.heuristic import heuristic,no_move
from src.v2.operations.validation import validate_transfers


def inputs(stock=None,capacity=None,departures=None,arrivals=None,budget=2,cost=1):
    s=replace(examples()[0]['scenario'],initial_stock=stock or {'A':3,'B':0},capacities=capacity or {'A':4,'B':4})
    d=departures or {'A':(0,)*24,'B':(2,)+(0,)*23};a=arrivals or {'A':(0,)*24,'B':(0,)*24}
    policy=OptimizationPolicy(move_budget=budget,arc_costs=(('A','B',cost),('B','A',cost)),
        cost_units='SYNTHETIC_EDGE_COST',shortage_weight=100,overflow_weight=100,movement_weight=1,solver_limit_s=.25)
    return PlanningInputs(s,d,a,policy,'a'*64)


def reference_node(stock,capacity,d,a):
    states={stock:0}
    for demand,arrivals in zip(d,a,strict=True):
        nxt={}
        for state,cost in states.items():
            for ud in range(demand+1):
                for ua in range(arrivals+1):
                    end=state-demand+arrivals+ud-ua
                    if 0<=end<=capacity:nxt[end]=min(nxt.get(end,10**9),cost+100*(ud+ua))
        states=nxt
    return min(states.values())


def test_optimizer_matches_independent_enumerated_transfer_and_slack_optimum():
    p=inputs();result=solve(p)
    candidates=[]
    for ab,ba in product(range(3),repeat=2):
        if ab+ba>2 or ab>3 or ba>0:continue
        stocks={'A':3-ab+ba,'B':ab-ba}
        if all(0<=stocks[n]<=4 for n in stocks):
            candidates.append(ab+ba+sum(reference_node(stocks[n],4,p.rounded_departures[n],p.rounded_arrivals[n]) for n in stocks))
    assert result['native_status']=='OPTIMAL' and result['objective']['total']==min(candidates)==2
    assert result['transfers']==[{'source':'A','destination':'B','bikes':2}]
    assert validate_transfers(p,result)['status']=='PASS_TRANSFER_FEASIBILITY'


@pytest.mark.parametrize('budget,stock',[(0,{'A':3,'B':0}),(2,{'A':0,'B':0})])
def test_zero_budget_or_empty_fleet_cannot_invent_bikes(budget,stock):
    p=inputs(stock=stock,budget=budget);r=solve(p)
    assert r['transfers']==[] and r['post_stock']==stock
    assert validate_transfers(p,r)['fleet_after']==sum(stock.values())


def test_full_destination_can_receive_with_simultaneous_initial_stock_departure():
    p=inputs(stock={'A':3,'B':2},capacity={'A':4,'B':2},budget=2)
    r=solve(p,policy_id='FIXED',fixed_transfers=[{'source':'A','destination':'B','bikes':1},{'source':'B','destination':'A','bikes':1}])
    assert r['post_stock']=={'A':3,'B':2}
    assert validate_transfers(p,r)['moved_bikes']==2


def test_heuristic_no_move_and_independent_integer_proofs():
    p=inputs();h=heuristic(p);zero=no_move(p)
    assert h['policy_id']=='HEURISTIC' and h['transfers']==[{'source':'A','destination':'B','bikes':2}]
    assert zero['policy_id']=='NO_MOVE' and zero['transfers']==[]
    assert heuristic(inputs(cost=101))['transfers']==[]
    invalid=copy.deepcopy(h);invalid['transfers'][0]['bikes']=True
    with pytest.raises(ValueError):validate_transfers(p,invalid)


@pytest.mark.parametrize('damage',['budget','source','capacity','arc','self','negative','objective','recurrence','lineage','post_type','objective_type'])
def test_independent_verifier_rejects_invalid_transfer_or_objective(damage):
    p=inputs();r=solve(p)
    if damage=='budget':r['transfers'][0]['bikes']=3
    elif damage=='source':r['transfers'][0].update(source='B',destination='A')
    elif damage=='capacity':r['post_stock']['B']=5
    elif damage=='arc':r['transfers'][0]['destination']='C'
    elif damage=='self':r['transfers'][0]['destination']='A'
    elif damage=='negative':r['transfers'][0]['bikes']=-1
    elif damage=='objective':r['objective']['total']+=1
    elif damage=='recurrence':r['hourly'][0]['stock']+=1
    elif damage=='post_type':r['post_stock']['B']=float(r['post_stock']['B'])
    elif damage=='objective_type':r['objective']['total']=float(r['objective']['total'])
    else:r['planning_hash']='wrong'
    with pytest.raises(ValueError):validate_transfers(p,r)


def test_round_half_up_and_input_bounds():
    p=inputs(departures={'A':(.5,)*24,'B':(1.5,)*24})
    assert p.rounded_departures['A']==(1,)*24 and p.rounded_departures['B']==(2,)*24
    for value in [-1,float('nan'),float('inf')]:
        with pytest.raises(ValueError):inputs(departures={'A':(value,)*24,'B':(0,)*24})
    with pytest.raises(ValueError):inputs(departures={'A':(1,),'B':(0,)*24})
    with pytest.raises(ValueError):inputs(cost=10**19)


def test_native_statuses_preserved_without_invented_timeout(monkeypatch):
    for status in [cp_model.OPTIMAL,cp_model.FEASIBLE,cp_model.UNKNOWN,cp_model.INFEASIBLE,cp_model.MODEL_INVALID]:
        info=status_info(status)
        assert info['has_incumbent']==(status in [cp_model.OPTIMAL,cp_model.FEASIBLE])
        assert info['termination_reason']=='NOT_REPORTED'
    monkeypatch.setattr(cp_model.CpSolver,'solve',lambda *a,**k:cp_model.UNKNOWN)
    r=solve(inputs());assert r['native_status']=='UNKNOWN' and r['transfers'] is None
    with pytest.raises(ValueError):validate_transfers(inputs(),r)


def test_semantic_plan_hash_excludes_runtime_and_changes_with_policy():
    p=inputs();a=solve(p);b=solve(p)
    assert a['plan_hash']==b['plan_hash']
    assert inputs(budget=1).planning_hash!=p.planning_hash
    with pytest.raises(TypeError):solve(p,future_events=[])


def test_installed_native_infeasible_and_invalid_statuses():
    for invalid in (False,True):
        model=cp_model.CpModel();x=model.new_int_var(1,0,'bad') if invalid else model.new_int_var(0,1,'x')
        if not invalid:model.add(x==0);model.add(x==1)
        solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=.25;solver.parameters.num_search_workers=1
        status=solver.solve(model)
        assert status==(cp_model.MODEL_INVALID if invalid else cp_model.INFEASIBLE)
