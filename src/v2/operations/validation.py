"""Independent event-ledger reconstruction; does not import simulator transitions."""

from src.v2.data.station_hour import contract_hash


def validate_transfers(inputs,result):
    """Reconstruct the complete simultaneous vector and C7 slack arithmetic independently."""
    if result.get('planning_hash')!=inputs.planning_hash or result.get('native_status') not in ('OPTIMAL','FEASIBLE'):
        raise ValueError('no compatible feasible plan')
    moves=result.get('transfers');s=inputs.scenario;p=inputs.policy
    if not isinstance(moves,list):raise ValueError('missing transfer vector')
    allowed={(i,j):cost for i,j,cost in p.arc_costs};seen=set();out={n:0 for n in s.initial_stock};incoming=dict(out);cost=0
    for row in moves:
        i=row.get('source');j=row.get('destination');quantity=row.get('bikes');arc=(i,j)
        if arc not in allowed or arc in seen or type(quantity) is not int or quantity<=0:raise ValueError('invalid transfer arc/quantity')
        seen.add(arc);out[i]+=quantity;incoming[j]+=quantity;cost+=allowed[arc]*quantity
    moved=sum(out.values());post={n:s.initial_stock[n]-out[n]+incoming[n] for n in out}
    if (not isinstance(result.get('post_stock'),dict) or any(type(v) is not int for v in result['post_stock'].values())
            or moved>p.move_budget or any(out[n]>s.initial_stock[n] or not 0<=post[n]<=s.capacities[n] for n in post)
            or sum(post.values())!=sum(s.initial_stock.values()) or result.get('post_stock')!=post):
        raise ValueError('transfer feasibility violation')
    rows=result.get('hourly')
    if not isinstance(rows,list) or len(rows)!=24*len(post):raise ValueError('hourly surrogate incomplete')
    previous=dict(post);d=inputs.rounded_departures;a=inputs.rounded_arrivals;keys=set();shortage=overflow=0
    for row in sorted(rows,key=lambda r:(r['lead'],r['node'])):
        n=row['node'];h=row['lead'];state=row['stock'];ud=row['shortage'];ua=row['overflow']
        if n not in post or type(h) is not int or not 1<=h<=24 or (n,h) in keys:raise ValueError('invalid hourly key')
        if any(type(v) is not int for v in (state,ud,ua)):raise ValueError('integer surrogate required')
        if not 0<=state<=s.capacities[n] or not 0<=ud<=d[n][h-1] or not 0<=ua<=a[n][h-1]:raise ValueError('surrogate bounds')
        if state!=previous[n]-d[n][h-1]+a[n][h-1]+ud-ua:raise ValueError('surrogate recurrence')
        previous[n]=state;keys.add((n,h));shortage+=ud;overflow+=ua
    objective=dict(shortage=shortage,overflow=overflow,movement_cost=cost,cost_units=p.cost_units,
        shortage_penalty=shortage*p.shortage_weight,overflow_penalty=overflow*p.overflow_weight,movement_penalty=cost*p.movement_weight)
    objective['total']=objective['shortage_penalty']+objective['overflow_penalty']+objective['movement_penalty']
    expected_hash=contract_hash(dict(planning_hash=inputs.planning_hash,policy_id=result['policy_id'],transfers=moves,post_stock=post))
    declared=result.get('objective')
    if (not isinstance(declared,dict) or any(type(declared.get(k)) is not int for k in objective if k!='cost_units')
            or objective!=declared or result.get('plan_hash')!=expected_hash):raise ValueError('objective or plan hash differs')
    return dict(status='PASS_TRANSFER_FEASIBILITY',moved_bikes=moved,fleet_before=sum(s.initial_stock.values()),
        fleet_after=sum(post.values()),objective_total=objective['total'],plan_hash=expected_hash)


def validate_replay(scenario,admission,result):
    if result.get('planning_hash')!=scenario.planning_hash or result.get('replay_hash')!=admission.replay_hash:
        raise ValueError('replay lineage differs')
    rows=result.get('ledger')
    if not isinstance(rows,list) or len(rows)!=len(admission.events):raise ValueError('event coverage differs')
    expected_events=[];occurrences=set();rides=set();nodes=set(scenario.capacities)
    for trip in admission.trips:
        if (trip.occurrence_id in occurrences or trip.start is None or trip.end is None
                or trip.start<scenario.origin or trip.end<=trip.start
                or trip.start_time_status!='UNAMBIGUOUS' or trip.end_time_status!='UNAMBIGUOUS'
                or trip.start_id_status!='SUPPORTED_RECORDED_ID' or trip.end_id_status!='SUPPORTED_RECORDED_ID'
                or trip.identity_status not in ('REPRESENTATIVE','OCCURRENCE_ONLY')):
            raise ValueError('invalid admitted linked trip')
        occurrences.add(trip.occurrence_id)
        if trip.ride_id is not None:
            if trip.ride_id in rides:raise ValueError('duplicate admitted linked trip')
            rides.add(trip.ride_id)
        region='INTERNAL' if trip.start_id in nodes and trip.end_id in nodes else 'OUTFLOW' if trip.start_id in nodes else 'INFLOW'
        found=False
        for kind,instant,node in [('DEPARTURE',trip.start,trip.start_id),('RETURN',trip.end,trip.end_id)]:
            if node in nodes and scenario.origin<=instant<scenario.end:
                found=True;expected_events.append(dict(timestamp_utc=instant.isoformat(),kind=kind,node=node,
                    occurrence_id=trip.occurrence_id,ride_key=trip.ride_id or 'occurrence:'+trip.occurrence_id,
                    region=region,event_id=trip.occurrence_id+':'+kind))
        if not found:raise ValueError('linked trip has no in-window event')
    first='RETURN' if scenario.tie_order=='RETURNS_FIRST' else 'DEPARTURE'
    expected_events.sort(key=lambda e:(e['timestamp_utc'],0 if e['kind']==first else 1,e['ride_key'],e['event_id']))
    if [e.payload() for e in admission.events]!=expected_events:raise ValueError('events contradict linked trip facts/order')
    stock=dict(scenario.initial_stock);flying=set();rejected=set();incoming=outgoing=0
    accepted_departures=rejected_departures=returns=full=cancelled=diversions=external_rejections=0
    for event,row in zip(admission.events,rows,strict=True):
        if (any(row.get(k)!=v for k,v in event.payload().items())
                or row.get('order_key')!=list(event.order_key(scenario))):raise ValueError('event identity/order differs')
        previous=(stock[event.node],len(flying),incoming,outgoing)
        if event.kind=='DEPARTURE':
            if stock[event.node]>0:
                stock[event.node]-=1;accepted_departures+=1
                if event.region=='INTERNAL':flying.add(event.occurrence_id);expected='DEPARTURE_ACCEPTED_INTERNAL'
                elif event.region=='OUTFLOW':outgoing+=1;expected='DEPARTURE_ACCEPTED_EXTERNAL'
                else:raise ValueError('invalid departure region')
            else:
                rejected_departures+=1;rejected.add(event.occurrence_id);expected='DEPARTURE_REJECTED_EMPTY'
        elif event.kind=='RETURN':
            if event.region=='INTERNAL' and event.occurrence_id in rejected:
                cancelled+=1;expected='RETURN_SUPPRESSED'
            else:
                if event.region=='INTERNAL':
                    if event.occurrence_id not in flying:raise ValueError('unmatched linked return')
                    flying.remove(event.occurrence_id)
                elif event.region!='INFLOW':raise ValueError('invalid return region')
                if stock[event.node]==scenario.capacities[event.node]:
                    full+=1
                    if event.region=='INTERNAL':outgoing+=1;diversions+=1;expected='RETURN_DIVERTED_FULL'
                    else:external_rejections+=1;expected='EXTERNAL_RETURN_REJECTED_FULL'
                else:
                    stock[event.node]+=1;returns+=1
                    if event.region=='INFLOW':incoming+=1;expected='RETURN_DOCKED_EXTERNAL'
                    else:expected='RETURN_DOCKED_INTERNAL'
        else:raise ValueError('invalid event kind')
        if row.get('outcome')!=expected:raise ValueError('event outcome contradicts independent replay')
        expected_fields=dict(stock_before=previous[0],stock_after=stock[event.node],transit_before=previous[1],
            transit_after=len(flying),external_in_before=previous[2],external_in_after=incoming,
            external_out_before=previous[3],external_out_after=outgoing)
        if any(type(row.get(k)) is not int or row[k]!=v for k,v in expected_fields.items()):
            raise ValueError('event state differs from reconstructed state')
        if (sum(stock.values())+len(flying)!=sum(scenario.initial_stock.values())+incoming-outgoing
                or any(not 0<=v<=scenario.capacities[n] for n,v in stock.items())):
            raise ValueError('independent conservation/capacity violation')
    expected_summary=dict(offered_events=len(rows),accepted_departures=accepted_departures,
        rejected_departures=rejected_departures,successful_returns=returns,full_dock_returns=full,
        suppressed_returns=cancelled,internal_diversions=diversions,external_returns_rejected=external_rejections,
        outstanding_internal_trips=len(flying),queue_status='NOT_APPLICABLE',
        rental_rejection_rate=rejected_departures/(accepted_departures+rejected_departures) if accepted_departures+rejected_departures else None,
        full_dock_return_rate=full/(returns+full) if returns+full else None)
    if (result.get('final_stock')!=stock or result.get('transit_ids')!=sorted(flying)
            or result.get('external_in')!=incoming or result.get('external_out')!=outgoing
            or result.get('summary')!=expected_summary):raise ValueError('final state or summary differs')
    return dict(status='PASS_SYNTHETIC_REPLAY',events_checked=len(rows),conservation_violations=0,
        capacity_violations=0,planning_hash=scenario.planning_hash,replay_hash=admission.replay_hash,
        result_hash=contract_hash(result),claim='Synthetic replay mechanics, not observed service failures')
