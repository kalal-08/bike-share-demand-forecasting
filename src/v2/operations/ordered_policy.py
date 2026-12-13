"""Two declared hourly service orders, not a guarantee about realized linked trips."""

from contextvars import ContextVar
from dataclasses import replace
import hashlib
from pathlib import Path

from ortools.sat.python import cp_model

from scripts.stage0_snapshot import save_json
from src.v2.contracts.optimization import OptimizationPolicy, PlanningInputs, MAX_INTEGER
from src.v2.data.station_hour import contract_hash
from src.v2.operations.optimizer import status_info

VERSION = 'ZONE_ORDERED_HOURLY_V2'
REFERENCE = 'EXACT_ANALYTIC_REFERENCE_V2'
ORDERS = ('DF', 'AF')
ACCOUNT = ContextVar('ordered_policy_account', default=None)


def charge(name, count):
    account = ACCOUNT.get()
    if account is not None:
        account(name, count)


def ordered_inputs(scenario, departures, arrivals, arcs, budget, forecast_hash, *, solver_limit_s=5):
    nodes = sorted(scenario.capacities)
    scenario = replace(scenario, capacities={n:scenario.capacities[n] for n in nodes},
        initial_stock={n:scenario.initial_stock[n] for n in nodes})
    policy = OptimizationPolicy(budget, tuple(sorted(arcs)), 'GEODESIC_PROXY_METERS',
        10001, 10001, 1, 1, solver_limit_s, VERSION)
    inputs = PlanningInputs(scenario, departures, arrivals, policy, forecast_hash)
    domain(inputs)
    return inputs


def domain(inputs):
    if not isinstance(inputs, PlanningInputs):
        raise ValueError('typed forecast-only planning inputs required')
    p, s = inputs.policy, inputs.scenario
    if (p.version != VERSION or (p.shortage_weight, p.overflow_weight, p.movement_weight) != (10001,10001,1)
            or p.cost_units != 'GEODESIC_PROXY_METERS' or p.move_budget > 10 or p.seed != 1
            or any(not 1 <= c <= 1000 for i,j,c in p.arc_costs)
            or any(k > 20 for k in s.capacities.values())):
        raise ValueError('ordered policy domain differs')
    d, a = inputs.rounded_departures, inputs.rounded_arrivals
    # Include both orders and conservative native expression/domain headroom.
    upper = 10001*2*sum(sum(d[n])+sum(a[n]) for n in s.capacities)
    upper += p.move_budget*sum(cost for i,j,cost in p.arc_costs)
    if upper > MAX_INTEGER:
        raise ValueError('unsafe two-scenario integer domain')
    charge('derived', 4*24*len(s.capacities))
    return d, a


def binding(inputs):
    files = {}
    for name in ('ordered_policy.py', 'ordered_validation.py', 'optimizer.py'):
        path = Path(__file__).with_name(name)
        files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    import importlib.metadata
    return dict(version=VERSION, planning_hash=inputs.planning_hash, orders=list(ORDERS),
        rounding='DECIMAL_HALF_UP_V1', reference_provenance=REFERENCE,
        implementation_hash=contract_hash(dict(files=files, ortools=importlib.metadata.version('ortools'))))


def trajectory(stock, capacity, departures, arrivals, order):
    if order not in ORDERS:
        raise ValueError('declared order required')
    charge('derived', 4*len(departures))
    rows = []
    for lead, (d, a) in enumerate(zip(departures, arrivals, strict=True), 1):
        start = stock
        if order == 'DF':
            served_d = min(stock, d)
            stock -= served_d
            served_a = min(a, capacity-stock)
            stock += served_a
        else:
            served_a = min(a, capacity-stock)
            stock += served_a
            served_d = min(stock, d)
            stock -= served_d
        rows.append(dict(lead=lead, start=start, stock=stock, served_departures=served_d,
            served_arrivals=served_a, shortage=d-served_d, overflow=a-served_a))
    return rows


def totals(rows):
    charge('derived', 2*len(rows))
    return dict(shortage=sum(r['shortage'] for r in rows), overflow=sum(r['overflow'] for r in rows))


def build_tables(inputs):
    d, a = domain(inputs)
    s = inputs.scenario
    references, allowed = {}, {}
    for n, capacity in s.capacities.items():
        values = {}
        for stock in range(capacity+1):
            values[stock] = {order:totals(trajectory(stock,capacity,d[n],a[n],order)) for order in ORDERS}
        base = values[s.initial_stock[n]]
        references[n] = base
        allowed[n] = [[stock, *[values[stock][q][f] for q in ORDERS for f in ('shortage','overflow')]]
            for stock in values if all(values[stock][q][f] <= base[q][f]
                for q in ORDERS for f in ('shortage','overflow'))]
        charge('derived', 12*(capacity+1))
    context = binding(inputs)
    body = dict(**context, totals=references)
    reference = dict(**body, reference_hash=contract_hash(body))
    result = dict(**context, reference=reference, allowed=allowed)
    result['tables_hash'] = contract_hash(result)
    return result


def plan_hash(result):
    return contract_hash({k:result[k] for k in ('version','planning_hash','implementation_hash',
        'reference_hash','tables_hash','transfers','post_stock','hourly','objective')})


def qualify(native_status, primary, baseline_primary, moved):
    if native_status in ('INFEASIBLE','MODEL_INVALID'):
        raise ValueError('integrity failure: valid NO_MOVE must be feasible')
    if native_status not in ('OPTIMAL','FEASIBLE'):
        return 'UNRESOLVED'
    if primary > baseline_primary:
        raise ValueError('forecast protection failure')
    if moved and primary >= baseline_primary:
        if native_status == 'OPTIMAL':
            raise ValueError('integrity failure: dominated movement marked OPTIMAL')
        return 'NONQUALIFYING_INCUMBENT'
    return 'PREDICTED_IMPROVEMENT' if primary < baseline_primary else 'NO_IMPROVEMENT'


def solve_ordered(inputs, tables):
    from src.v2.operations.ordered_validation import validate_tables
    validate_tables(inputs, tables)
    d, a = domain(inputs)
    p, s = inputs.policy, inputs.scenario
    model = cp_model.CpModel()
    moves = {(i,j):model.new_int_var(0,min(p.move_budget,s.initial_stock[i]),f'x_{i}_{j}')
        for i,j,cost in p.arc_costs}
    model.add(sum(moves.values()) <= p.move_budget)
    stocks, scores = {}, []
    for n, k in s.capacities.items():
        outgoing = sum(v for (i,j),v in moves.items() if i == n)
        incoming = sum(v for (i,j),v in moves.items() if j == n)
        model.add(outgoing <= s.initial_stock[n])
        z = model.new_int_var(0,k,'post_'+n)
        model.add(z == s.initial_stock[n]-outgoing+incoming)
        stocks[n] = z
        rows = tables['allowed'][n]
        variables = [model.new_int_var(0,max(row[c] for row in rows),f'score_{n}_{c}') for c in range(1,5)]
        model.add_allowed_assignments([z,*variables], rows)
        scores.extend(variables)
    model.add(sum(stocks.values()) == sum(s.initial_stock.values()))
    model.minimize(10001*sum(scores)+sum(c*moves[i,j] for i,j,c in p.arc_costs))
    charge('derived', 1000+10*len(p.arc_costs)+20*len(s.capacities))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = p.solver_limit_s
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1
    native_status = solver.solve(model)
    result = dict(**binding(inputs), **status_info(native_status), reference_hash=tables['reference']['reference_hash'],
        tables_hash=tables['tables_hash'], transfers=None, post_stock=None, hourly=None, objective=None,
        solver_limit_s=p.solver_limit_s, solver_workers=1, solver_seed=1,
        solver_wall_seconds=solver.wall_time, planning_qualification='UNRESOLVED')
    if not result['has_incumbent']:
        qualify(result['native_status'],0,0,0)
        return result
    result['transfers'] = [dict(source=i,destination=j,bikes=solver.value(moves[i,j]))
        for i,j,c in p.arc_costs if solver.value(moves[i,j])]
    result['post_stock'] = {n:solver.value(z) for n,z in stocks.items()}
    result['hourly'] = {n:{q:trajectory(result['post_stock'][n],s.capacities[n],d[n],a[n],q)
        for q in ORDERS} for n in s.capacities}
    primary = sum(totals(result['hourly'][n][q])[f] for n in s.capacities for q in ORDERS for f in ('shortage','overflow'))
    baseline = sum(v for node in tables['reference']['totals'].values() for row in node.values() for v in row.values())
    movement = sum(c*solver.value(moves[i,j]) for i,j,c in p.arc_costs)
    result['objective'] = dict(primary=primary, movement_cost=movement, total=10001*primary+movement,
        cost_units='GEODESIC_PROXY_METERS')
    result['best_bound_reported_float'] = solver.best_objective_bound
    result['planning_qualification'] = qualify(result['native_status'],primary,baseline,
        sum(t['bikes'] for t in result['transfers']))
    result['plan_hash'] = plan_hash(result)
    return result


def freeze_ordered(work, inputs):
    """One immutable planning bundle, never an authentic replay acceptance receipt."""
    from src.v2.operations.ordered_validation import validate_ordered
    work = Path(work)
    if (work/'accepted.json').exists():
        return read_ordered(work,inputs)
    if work.exists() and any(work.iterdir()):
        raise ValueError('unfinished ordered checkpoint; no automatic retry')
    work.mkdir(parents=True,exist_ok=True)
    save_json(work/'intent.json',binding(inputs))
    tables = build_tables(inputs)
    save_json(work/'tables.json',tables)
    result = solve_ordered(inputs,tables)
    save_json(work/'result.json',result)
    verification = validate_ordered(inputs,tables,result)
    if result['planning_qualification'] == 'NONQUALIFYING_INCUMBENT':
        raise ValueError('nonqualifying incumbent retained without publication')
    body = dict(status='SYNTHETIC_PLANNING_VERIFIED_NOT_REPLAY_ACCEPTANCE', **binding(inputs),
        files={name:hashlib.sha256((work/name).read_bytes()).hexdigest()
            for name in ('tables.json','result.json')}, verification=verification)
    save_json(work/'verification.json',verification)
    save_json(work/'accepted.json',body)
    return read_ordered(work,inputs)


def read_ordered(work, inputs):
    import json
    from src.v2.operations.ordered_validation import validate_ordered
    work = Path(work)
    accepted = json.loads((work/'accepted.json').read_bytes())
    if any(accepted.get(k) != v for k,v in binding(inputs).items()):
        raise ValueError('ordered cache contract/lineage differs')
    raw = {name:(work/name).read_bytes() for name in ('tables.json','result.json')}
    if {n:hashlib.sha256(v).hexdigest() for n,v in raw.items()} != accepted['files']:
        raise ValueError('ordered cache hashes differ')
    tables, result = json.loads(raw['tables.json']), json.loads(raw['result.json'])
    verification = validate_ordered(inputs,tables,result)
    if (accepted.get('status') != 'SYNTHETIC_PLANNING_VERIFIED_NOT_REPLAY_ACCEPTANCE'
            or accepted.get('verification') != verification
            or result['planning_qualification'] == 'NONQUALIFYING_INCUMBENT'):
        raise ValueError('ordered cache verification differs')
    return dict(accepted=accepted,tables=tables,result=result)
