"""Deterministic diversion-only replay against frozen synthetic inventories."""

from collections import Counter
from src.v2.contracts.scenario import POLICY


def replay(scenario,admission,*,max_events=10000):
    if admission.planning_hash!=scenario.planning_hash:raise ValueError('planning/admission identity differs')
    if type(max_events) is not int or max_events<=0 or len(admission.events)>max_events:
        raise ValueError('event limit exceeded')
    if list(admission.events)!=sorted(admission.events,key=lambda e:e.order_key(scenario)):
        raise ValueError('events are not in frozen order')
    if len({e.event_id for e in admission.events})!=len(admission.events):raise ValueError('duplicate event')
    stock=dict(scenario.initial_stock);transit=set();rejected=set();inflow=outflow=0;ledger=[]
    for e in admission.events:
        before=(stock[e.node],len(transit),inflow,outflow)
        if e.kind=='DEPARTURE':
            if stock[e.node]==0:
                outcome='DEPARTURE_REJECTED_EMPTY';rejected.add(e.occurrence_id)
            else:
                stock[e.node]-=1
                if e.region=='INTERNAL':transit.add(e.occurrence_id);outcome='DEPARTURE_ACCEPTED_INTERNAL'
                else:outflow+=1;outcome='DEPARTURE_ACCEPTED_EXTERNAL'
        elif e.kind=='RETURN' and e.region=='INTERNAL':
            if e.occurrence_id in rejected:outcome='RETURN_SUPPRESSED'
            else:
                if e.occurrence_id not in transit:raise ValueError('return has no accepted departure')
                transit.remove(e.occurrence_id)
                if stock[e.node]<scenario.capacities[e.node]:stock[e.node]+=1;outcome='RETURN_DOCKED_INTERNAL'
                else:outflow+=1;outcome='RETURN_DIVERTED_FULL'
        elif e.kind=='RETURN' and e.region=='INFLOW':
            # Regional entry occurs only at accepted docking, not at an offered full-dock return.
            if stock[e.node]<scenario.capacities[e.node]:stock[e.node]+=1;inflow+=1;outcome='RETURN_DOCKED_EXTERNAL'
            else:outcome='EXTERNAL_RETURN_REJECTED_FULL'
        else:raise ValueError('unsupported event class')
        if (any(not 0<=v<=scenario.capacities[n] for n,v in stock.items())
                or sum(stock.values())+len(transit)!=sum(scenario.initial_stock.values())+inflow-outflow):
            raise ValueError('SIMULATION_INVALID: stock or conservation')
        ledger.append({**e.payload(),'order_key':list(e.order_key(scenario)),
            'stock_before':before[0],'stock_after':stock[e.node],
            'transit_before':before[1],'transit_after':len(transit),
            'external_in_before':before[2],'external_in_after':inflow,
            'external_out_before':before[3],'external_out_after':outflow,'outcome':outcome})
    counts=Counter(x['outcome'] for x in ledger)
    accepted=counts['DEPARTURE_ACCEPTED_INTERNAL']+counts['DEPARTURE_ACCEPTED_EXTERNAL']
    rejected_count=counts['DEPARTURE_REJECTED_EMPTY']
    docked=counts['RETURN_DOCKED_INTERNAL']+counts['RETURN_DOCKED_EXTERNAL']
    full=counts['RETURN_DIVERTED_FULL']+counts['EXTERNAL_RETURN_REJECTED_FULL']
    summary=dict(offered_events=len(ledger),accepted_departures=accepted,rejected_departures=rejected_count,
        successful_returns=docked,full_dock_returns=full,suppressed_returns=counts['RETURN_SUPPRESSED'],
        internal_diversions=counts['RETURN_DIVERTED_FULL'],external_returns_rejected=counts['EXTERNAL_RETURN_REJECTED_FULL'],
        outstanding_internal_trips=len(transit),queue_status='NOT_APPLICABLE',
        rental_rejection_rate=rejected_count/(accepted+rejected_count) if accepted+rejected_count else None,
        full_dock_return_rate=full/(docked+full) if docked+full else None)
    return dict(planning_hash=scenario.planning_hash,replay_hash=admission.replay_hash,policy=POLICY,
        ledger=ledger,final_stock=stock,transit_ids=sorted(transit),external_in=inflow,external_out=outflow,summary=summary)
