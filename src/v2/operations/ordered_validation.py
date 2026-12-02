"""Independent ordered-service arithmetic; never calls the production scorer/table builder."""

from src.v2.data.station_hour import contract_hash
from src.v2.operations.ordered_policy import binding, domain, charge, ORDERS, plan_hash, qualify


def _path(stock, capacity, demands, arrivals, order):
    charge('derived', 4*len(demands))
    result = []
    for hour in range(24):
        start = stock
        departure, arrival = demands[hour], arrivals[hour]
        rejected = overflow = 0
        for kind in (('take','dock') if order == 'DF' else ('dock','take')):
            if kind == 'take':
                rejected = max(0,departure-stock)
                stock = max(0,stock-departure)
            else:
                overflow = max(0,stock+arrival-capacity)
                stock = min(capacity,stock+arrival)
        result.append(dict(lead=hour+1,start=start,stock=stock,served_departures=departure-rejected,
            served_arrivals=arrival-overflow,shortage=rejected,overflow=overflow))
    return result


def _sum(rows):
    charge('derived', 2*len(rows))
    rejected = overflow = 0
    for row in rows:
        rejected += row['shortage']
        overflow += row['overflow']
    return dict(shortage=rejected,overflow=overflow)


def _exact_equal(actual, expected):
    # Canonical hashing distinguishes booleans/floats from declared integer fields.
    return contract_hash(actual) == contract_hash(expected)


def validate_tables(inputs, tables):
    d, a = domain(inputs)
    context = binding(inputs)
    if any(tables.get(k) != v for k,v in context.items()):
        raise ValueError('table version/lineage differs')
    totals, allowed = {}, {}
    for node, capacity in inputs.scenario.capacities.items():
        rows = {}
        for stock in range(capacity+1):
            rows[stock] = {q:_sum(_path(stock,capacity,d[node],a[node],q)) for q in ORDERS}
        baseline = rows[inputs.scenario.initial_stock[node]]
        totals[node] = baseline
        allowed[node] = []
        for stock, orders in rows.items():
            if any(orders[q][f] > baseline[q][f] for q in ORDERS for f in ('shortage','overflow')):
                continue
            allowed[node].append([stock,orders['DF']['shortage'],orders['DF']['overflow'],
                orders['AF']['shortage'],orders['AF']['overflow']])
        charge('derived', 12*(capacity+1))
    reference_body = dict(**context,totals=totals)
    reference = dict(**reference_body,reference_hash=contract_hash(reference_body))
    expected = dict(**context,reference=reference,allowed=allowed)
    expected['tables_hash'] = contract_hash(expected)
    if not _exact_equal(tables,expected):
        raise ValueError('reference or complete allowed table differs')
    return dict(status='PASS_COMPLETE_TABLES',reference_hash=reference['reference_hash'],
        allowed_counts={n:len(v) for n,v in allowed.items()})


def validate_ordered(inputs, tables, result):
    table_check = validate_tables(inputs,tables)
    context = binding(inputs)
    if (any(result.get(k) != v for k,v in context.items())
            or result.get('reference_hash') != tables['reference']['reference_hash']
            or result.get('tables_hash') != tables['tables_hash']):
        raise ValueError('ordered result version/reference differs')
    status = result.get('native_status')
    if status not in ('OPTIMAL','FEASIBLE') or result.get('has_incumbent') is not True:
        raise ValueError('no valid incumbent for independent verification')
    s, p = inputs.scenario, inputs.policy
    stocks = dict(s.initial_stock)
    outgoing = {n:0 for n in stocks}
    arcs = {(i,j):c for i,j,c in p.arc_costs}
    seen, cost, moved = set(), 0, 0
    transfers = result.get('transfers')
    if not isinstance(transfers,list):
        raise ValueError('explicit transfer vector required')
    for row in transfers:
        key, count = (row['source'],row['destination']), row['bikes']
        if set(row) != {'source','destination','bikes'} or key not in arcs or key in seen or type(count) is not int or count <= 0:
            raise ValueError('invalid transfer arc/count')
        seen.add(key)
        i,j = key
        outgoing[i] += count
        stocks[i] -= count
        stocks[j] += count
        moved += count
        cost += arcs[key]*count
    if (moved > p.move_budget or any(outgoing[n] > s.initial_stock[n]
            or not 0 <= stocks[n] <= s.capacities[n] for n in stocks)
            or sum(stocks.values()) != sum(s.initial_stock.values())
            or not _exact_equal(stocks,result.get('post_stock'))):
        raise ValueError('physical transfer feasibility differs')
    d, a = inputs.rounded_departures, inputs.rounded_arrivals
    hourly, primary, baseline = {}, 0, 0
    for n in stocks:
        hourly[n] = {}
        if stocks[n] not in {r[0] for r in tables['allowed'][n]}:
            raise ValueError('selected stock not allowed')
        for q in ORDERS:
            rows = _path(stocks[n],s.capacities[n],d[n],a[n],q)
            hourly[n][q] = rows
            totals = _sum(rows)
            for f in ('shortage','overflow'):
                reference = tables['reference']['totals'][n][q][f]
                if totals[f] > reference:
                    raise ValueError('station/order forecast protection differs')
                baseline += reference
                primary += totals[f]
    objective = dict(primary=primary,movement_cost=cost,total=10001*primary+cost,cost_units='GEODESIC_PROXY_METERS')
    if (not _exact_equal(hourly,result.get('hourly')) or not _exact_equal(objective,result.get('objective'))
            or result.get('plan_hash') != plan_hash(result)
            or result.get('planning_qualification') != qualify(status,primary,baseline,moved)):
        raise ValueError('trajectory, objective or qualification differs')
    charge('derived', 1000+20*len(arcs)+20*len(stocks))
    return dict(status='PASS_ORDERED_FORECAST_ONLY',plan_hash=result['plan_hash'],
        moved_bikes=moved,objective=objective,allowed_counts=table_check['allowed_counts'],
        scope='TWO_FIXED_ORDERS_NOT_REALIZED_SERVICE_PROTECTION')
