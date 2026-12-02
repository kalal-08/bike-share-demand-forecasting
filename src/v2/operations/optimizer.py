"""Exact canonical C7 hourly surrogate, separate from observed event replay."""

from ortools.sat.python import cp_model
import time

from src.v2.contracts.optimization import PlanningInputs
from src.v2.data.station_hour import contract_hash

ZONE_VERSION='ZONE_C7_STATION_TOTALS_V1'

def status_info(status):
    names={cp_model.OPTIMAL:'OPTIMAL',cp_model.FEASIBLE:'FEASIBLE',cp_model.INFEASIBLE:'INFEASIBLE',
        cp_model.UNKNOWN:'UNKNOWN',cp_model.MODEL_INVALID:'MODEL_INVALID'}
    if status not in names:raise ValueError('unknown native solver status')
    return dict(native_status=names[status],has_incumbent=status in (cp_model.OPTIMAL,cp_model.FEASIBLE),termination_reason='NOT_REPORTED')


def solve(inputs,*,policy_id='OPTIMIZED',fixed_transfers=None,station_limits=None):
    if not isinstance(inputs,PlanningInputs):raise ValueError('typed forecast-only planning inputs required')
    model=cp_model.CpModel();p=inputs.policy;s=inputs.scenario
    if station_limits is not None:
        if (p.version!=ZONE_VERSION or set(station_limits)!=set(s.capacities)
                or any(set(v)!={'shortage','overflow'} or any(type(x) is not int or x<0 for x in v.values())
                       for v in station_limits.values())):
            raise ValueError('invalid versioned station limits')
    elif p.version==ZONE_VERSION and policy_id=='OPTIMIZED':
        raise ValueError('zone optimization requires frozen station limits')
    d=inputs.rounded_departures;a=inputs.rounded_arrivals;stock={};moves={};hourly=[]
    for i,j,cost in p.arc_costs:moves[i,j]=model.new_int_var(0,min(p.move_budget,s.initial_stock[i]),f'x_{i}_{j}')
    if fixed_transfers is not None:
        fixed={}
        for t in fixed_transfers:
            key=(t['source'],t['destination']);value=t['bikes']
            if key not in moves or key in fixed or type(value) is not int or value<0:raise ValueError('invalid fixed transfer')
            fixed[key]=value
        for key,var in moves.items():model.add(var==fixed.get(key,0))
    model.add(sum(moves.values())<=p.move_budget)
    for n,k in s.capacities.items():
        out=sum(x for (i,j),x in moves.items() if i==n);incoming=sum(x for (i,j),x in moves.items() if j==n)
        model.add(out<=s.initial_stock[n]);stock[n]=model.new_int_var(0,k,'post_'+n)
        model.add(stock[n]==s.initial_stock[n]-out+incoming)
        previous=stock[n]
        for h in range(24):
            state=model.new_int_var(0,k,f'S_{n}_{h}');ud=model.new_int_var(0,d[n][h],f'uD_{n}_{h}');ua=model.new_int_var(0,a[n][h],f'uA_{n}_{h}')
            model.add(state==previous-d[n][h]+a[n][h]+ud-ua)
            hourly.append((n,h+1,state,ud,ua));previous=state
    if station_limits is not None:
        for n,limits in station_limits.items():
            model.add(sum(row[3] for row in hourly if row[0]==n)<=limits['shortage'])
            model.add(sum(row[4] for row in hourly if row[0]==n)<=limits['overflow'])
    model.add(sum(stock.values())==sum(s.initial_stock.values()))
    model.minimize(p.shortage_weight*sum(row[3] for row in hourly)+p.overflow_weight*sum(row[4] for row in hourly)
        +p.movement_weight*sum(cost*moves[i,j] for i,j,cost in p.arc_costs))
    solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=p.solver_limit_s
    solver.parameters.num_search_workers=1;solver.parameters.random_seed=p.seed
    started=time.monotonic();status=solver.solve(model);elapsed=time.monotonic()-started
    result={**status_info(status),'policy_id':policy_id,'planning_hash':inputs.planning_hash,
        'solver_mode':'FIXED_PLAN_SCORE' if fixed_transfers is not None else 'TRANSFER_OPTIMIZATION',
        'solver_limit_s':p.solver_limit_s,'solver_wall_seconds':elapsed,'solver_seed':p.seed,'solver_workers':1,
        'transfers':None,'post_stock':None,'objective':None,'hourly':None,'plan_hash':None}
    if not result['has_incumbent']:return result
    transfers=[dict(source=i,destination=j,bikes=solver.value(moves[i,j])) for i,j,c in p.arc_costs if solver.value(moves[i,j])]
    states=[dict(node=n,lead=h,stock=solver.value(v),shortage=solver.value(ud),overflow=solver.value(ua)) for n,h,v,ud,ua in hourly]
    shortage=sum(x['shortage'] for x in states);overflow=sum(x['overflow'] for x in states)
    cost=sum(c*solver.value(moves[i,j]) for i,j,c in p.arc_costs)
    objective=dict(shortage=shortage,overflow=overflow,movement_cost=cost,cost_units=p.cost_units,
        shortage_penalty=p.shortage_weight*shortage,overflow_penalty=p.overflow_weight*overflow,movement_penalty=p.movement_weight*cost)
    objective['total']=objective['shortage_penalty']+objective['overflow_penalty']+objective['movement_penalty']
    result.update(transfers=transfers,post_stock={n:solver.value(v) for n,v in stock.items()},hourly=states,objective=objective,
        best_bound=solver.best_objective_bound,absolute_gap=max(0,objective['total']-solver.best_objective_bound))
    result['plan_hash']=contract_hash(dict(planning_hash=inputs.planning_hash,policy_id=policy_id,transfers=transfers,post_stock=result['post_stock']))
    return result
