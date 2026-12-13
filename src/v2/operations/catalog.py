"""Manifest-bound finite scenario views; no source access, solving or replay."""
from src.v2.operations.artifacts import checked_json


def node_metrics(nodes,ledger):
    result={n:dict(offered_events=0,offered_departures=0,accepted_departures=0,rejected_departures=0,
        offered_returns=0,attempted_returns=0,successful_returns=0,full_dock_returns=0,suppressed_returns=0) for n in nodes}
    departures={'DEPARTURE_ACCEPTED_EXTERNAL','DEPARTURE_ACCEPTED_INTERNAL','DEPARTURE_REJECTED_EMPTY'}
    returns={'RETURN_DOCKED_EXTERNAL','RETURN_DOCKED_INTERNAL','EXTERNAL_RETURN_REJECTED_FULL',
        'RETURN_DIVERTED_FULL','RETURN_SUPPRESSED'}
    for row in ledger:
        value=result[row['node']];outcome=row['outcome'];value['offered_events']+=1
        if outcome in departures and row['kind']=='DEPARTURE':
            value['offered_departures']+=1
            value['rejected_departures']+=int(outcome=='DEPARTURE_REJECTED_EMPTY')
            value['accepted_departures']+=int(outcome!='DEPARTURE_REJECTED_EMPTY')
        elif outcome in returns and row['kind']=='RETURN':
            value['offered_returns']+=1;value['suppressed_returns']+=int(outcome=='RETURN_SUPPRESSED')
            value['attempted_returns']+=int(outcome!='RETURN_SUPPRESSED')
            value['successful_returns']+=int(outcome in {'RETURN_DOCKED_EXTERNAL','RETURN_DOCKED_INTERNAL'})
            value['full_dock_returns']+=int(outcome in {'EXTERNAL_RETURN_REJECTED_FULL','RETURN_DIVERTED_FULL'})
        else:raise ValueError('unsupported event outcome')
    for value in result.values():
        value['rental_rejection_rate']=value['rejected_departures']/value['offered_departures'] if value['offered_departures'] else None
        value['full_dock_return_rate']=value['full_dock_returns']/value['attempted_returns'] if value['attempted_returns'] else None
    return result


def read_selection(ref,root,scenario_id,policy,*,check=lambda:None):
    manifest=checked_json(ref,root,check)
    if manifest.get('status')!='STAGE6_PASS_RESEARCH_SCOPE':raise ValueError('catalog is not accepted')
    catalog=checked_json(manifest['catalog'],root,check)
    if scenario_id not in catalog['cases'] or policy not in ('NO_MOVE','HEURISTIC','OPTIMIZED'):
        raise ValueError('unsupported scenario/policy selection')
    case=checked_json(catalog['cases'][scenario_id],root,check)
    if case['scenario']['scenario_id']!=scenario_id or set(case['policies'])!={'NO_MOVE','HEURISTIC','OPTIMIZED'}:
        raise ValueError('catalog selection identity differs')
    selected=case['policies'][policy]
    configuration={}
    if manifest.get('schema_version')=='STAGE6_ANALYTICAL_V1':
        configurations=checked_json(manifest['configurations'],root,check)
        if scenario_id not in configurations:raise ValueError('scenario configuration unavailable')
        configuration=configurations[scenario_id]
    return dict(scenario=case['scenario'],policy=policy,forecast=case['forecast'],source_scope=case['source_scope'],
        geometry=case['geometry'],node_support=case['node_support'],admission=case['admission'],
        planning_hash=case['planning_hash'],forecast_hash=case['forecast_hash'],inventory=case['inventory'],
        transfer_abstraction=case['transfer_abstraction'],rights=case['rights'],configuration=configuration,**selected)
