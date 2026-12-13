"""One deterministic forecast-pressure heuristic under the same transfer constraints."""

from src.v2.operations.optimizer import solve


def no_move(inputs):return solve(inputs,policy_id='NO_MOVE',fixed_transfers=[])


def heuristic(inputs):
    p=inputs.policy;s=inputs.scenario;stock=dict(s.initial_stock);outgoing={n:0 for n in stock};target={}
    for n in stock:
        net=peak=0
        for d,a in zip(inputs.rounded_departures[n],inputs.rounded_arrivals[n],strict=True):
            net+=d-a;peak=max(peak,net)
        target[n]=min(s.capacities[n],peak)
    remaining=p.move_budget;transfers=[]
    for i,j,cost in sorted(p.arc_costs,key=lambda arc:(arc[2],arc[0],arc[1])):
        # Positive receiver pressure is a heuristic benefit proxy, not the full C7 optimum.
        if p.shortage_weight<=p.movement_weight*cost:continue
        quantity=min(max(0,stock[i]-target[i]),max(0,target[j]-stock[j]),remaining,
            s.initial_stock[i]-outgoing[i],s.capacities[j]-stock[j])
        if quantity:
            transfers.append(dict(source=i,destination=j,bikes=quantity));stock[i]-=quantity;stock[j]+=quantity
            outgoing[i]+=quantity;remaining-=quantity
    result=solve(inputs,policy_id='HEURISTIC',fixed_transfers=transfers)
    result['heuristic_rule']='MAX_CUMULATIVE_DEPARTURE_PRESSURE_CHEAPEST_ARC_V1'
    return result
