"""Versioned C7 whole-window station safeguards; evaluation never selects plans."""

from dataclasses import replace
from datetime import datetime
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from scripts.stage7_zone_readiness import retrospective_assessment, distance_metres, connected_groups
from src.v2.contracts.optimization import OptimizationPolicy, PlanningInputs
from src.v2.data.station_hour import contract_hash
from src.v2.operations.artifacts import pin, checked_json
from src.v2.operations.compare import planning_from_rows, evaluate_frozen
from src.v2.operations.extraction import FIELDS
from src.v2.operations.catalog import node_metrics
from src.v2.operations.heuristic import no_move, heuristic
from src.v2.operations.optimizer import solve, ZONE_VERSION
from src.v2.operations.validation import validate_transfers

VERSION=ZONE_VERSION


def planning_graph(points):
    if not 0<len(points)<=100 or any(len(p)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) for v in p)
            or not -90<=p[0]<=90 or not -180<=p[1]<=180 for p in points.values()):
        raise ValueError('bounded paired planning points required')
    nodes=sorted(points)
    if len(connected_groups(points,1000)['components'])!=1:raise ValueError('connected planning graph required')
    arcs=[]
    for i in nodes:
        for j in nodes:
            if i==j:continue
            distance=distance_metres(points[i],points[j])
            if distance<=1000:arcs.append((i,j,max(1,math.floor(distance+.5))))
    return dict(nodes=nodes,arcs=arcs,graph_sha256=contract_hash(dict(nodes=nodes,points=points,radius_metres=1000)),
        rounding='NEAREST_INTEGER_METER_HALF_UP_MINIMUM_ONE',geometry='SYNTHETIC_RETROSPECTIVE_MONTHLY_POINTS')


def zone_inputs(scenario,departures,arrivals,arcs,budget,forecast_hash,*,solver_limit_s=5):
    nodes=sorted(scenario.capacities)
    if set(departures)!=set(nodes) or set(arrivals)!=set(nodes):
        raise ValueError('TRAJECTORY_INCOMPLETE or unexpected station population')
    scenario=replace(scenario,capacities={n:scenario.capacities[n] for n in nodes},
                     initial_stock={n:scenario.initial_stock[n] for n in nodes})
    policy=OptimizationPolicy(budget,tuple(sorted(arcs)),'GEODESIC_PROXY_METERS',10001,10001,1,
                              scenario.seed,solver_limit_s,VERSION)
    result=PlanningInputs(scenario,{n:departures[n] for n in nodes},{n:arrivals[n] for n in nodes},policy,forecast_hash)
    _domain(result)
    return result


def _domain(inputs):
    p=inputs.policy
    if (p.version!=VERSION or (p.shortage_weight,p.overflow_weight,p.movement_weight)!=(10001,10001,1)
            or p.move_budget>10 or any(c>1000 for i,j,c in p.arc_costs)
            or p.cost_units!='GEODESIC_PROXY_METERS'):
        raise ValueError('zone policy objective domain differs')


def _totals(inputs,result):
    validate_transfers(inputs,result)
    totals={n:dict(shortage=0,overflow=0) for n in inputs.scenario.capacities}
    for row in result['hourly']:
        for field in ('shortage','overflow'):totals[row['node']][field]+=row[field]
    return totals


def freeze_reference(inputs,result):
    _domain(inputs)
    if result.get('native_status')!='OPTIMAL':raise ValueError('NO_MOVE reference requires OPTIMAL')
    if result.get('policy_id')!='NO_MOVE' or result.get('transfers')!=[]:
        raise ValueError('reference must be fixed NO_MOVE')
    totals=_totals(inputs,result)
    body=dict(version=VERSION,planning_hash=inputs.planning_hash,station_totals=totals,
              result=json.loads(json.dumps(result)),result_hash=contract_hash(result))
    return dict(**body,reference_hash=contract_hash(body))


def _reference(inputs,reference):
    if freeze_reference(inputs,reference['result'])!=reference:
        raise ValueError('frozen reference differs')


def solve_zone(inputs,reference):
    _reference(inputs,reference)
    result=solve(inputs,station_limits=reference['station_totals'])
    return dict(**result,zone_policy_version=VERSION,reference_hash=reference['reference_hash'])


def validate_zone(inputs,reference,result):
    _reference(inputs,reference)
    totals=_totals(inputs,result)
    if (result.get('zone_policy_version')!=VERSION or result.get('reference_hash')!=reference['reference_hash']
            or result.get('policy_id')!='OPTIMIZED'):
        raise ValueError('zone result reference/version differs')
    if any(totals[n][field]>reference['station_totals'][n][field]
           for n in totals for field in ('shortage','overflow')):
        raise ValueError('station protection violation')
    return dict(status='PASS_ZONE_SURROGATE_PROTECTION',reference_hash=reference['reference_hash'],
                station_totals=totals,scope='WHOLE_24_HOUR_C7_SURROGATE_NOT_REALIZED_FAILURES')


def _implementation():
    files=[Path(__file__),Path(__file__).with_name('optimizer.py'),Path(__file__).with_name('heuristic.py'),
           Path(__file__).with_name('validation.py'),Path(__file__).with_name('compare.py'),
           Path(__file__).parent.parent/'contracts/optimization.py']
    return contract_hash(dict(files={str(p.name):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                              ortools=importlib.metadata.version('ortools'),version=VERSION))


def read_zone_plans(ref,root,inputs,*,check=lambda:None):
    state=checked_json(ref,root,check)
    if (state.get('status')!='FROZEN_ZONE_PLANS_NOT_REPLAY_ACCEPTANCE'
            or state.get('input_key')!=contract_hash([inputs.planning_hash,_implementation()])):
        raise ValueError('zone plan lineage differs')
    plans={name:checked_json(p,root,check) for name,p in state['plans'].items()}
    if set(plans)!={'NO_MOVE','HEURISTIC','OPTIMIZED'}:raise ValueError('complete policy population required')
    reference=checked_json(state['reference'],root,check)
    if freeze_reference(inputs,plans['NO_MOVE'])!=reference:raise ValueError('reference checkpoint differs')
    if plans['HEURISTIC'].get('policy_id')!='HEURISTIC':raise ValueError('heuristic identity differs')
    validate_transfers(inputs,plans['HEURISTIC']);validate_zone(inputs,reference,plans['OPTIMIZED'])
    return dict(planning_hash=inputs.planning_hash,plans=plans,reference=reference,manifest=ref)


def freeze_zone_plans(work,inputs,*,check=lambda:None):
    _domain(inputs)
    work=Path(work).resolve();manifest=work/'manifest.json'
    if manifest.exists():
        ref=pin(manifest,check);read_zone_plans(ref,work,inputs,check=check);return ref
    if work.exists() and any(work.iterdir()):raise ValueError('unfinished zone plan; explicit recovery required')
    work.mkdir(parents=True,exist_ok=True)
    with (work/'writer.lock').open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),planning_hash=inputs.planning_hash),stream)
    state=dict(input_key=contract_hash([inputs.planning_hash,_implementation()]),version=VERSION,
               planning_hash=inputs.planning_hash,plans={},solver_version=importlib.metadata.version('ortools'))
    save_json(work/'planning.json',inputs.payload())
    save_json(work/'intent.json',state)
    for name in ('NO_MOVE','HEURISTIC','OPTIMIZED'):
        check();save_json(work/(name+'_intent.json'),dict(status='STARTED',planning_hash=inputs.planning_hash))
        if name=='NO_MOVE':result=no_move(inputs)
        elif name=='HEURISTIC':result=heuristic(inputs)
        else:result=solve_zone(inputs,reference)
        save_json(work/(name+'.json'),result)
        state['plans'][name]=pin(work/(name+'.json'),check)
        save_json(work/'descriptor.json',state)
        # Persist native results before validation, including unresolved/invalid statuses.
        if name=='NO_MOVE':
            reference=freeze_reference(inputs,result)
            save_json(work/'reference.json',reference);state['reference']=pin(work/'reference.json',check)
        elif name=='HEURISTIC':validate_transfers(inputs,result)
        else:validate_zone(inputs,reference,result)
    save_json(manifest,dict(**state,status='FROZEN_ZONE_PLANS_NOT_REPLAY_ACCEPTANCE'))
    (work/'writer.lock').rename(work/'completed_owner.json')
    return pin(manifest,check)


def _input_path(ref,root,meter):
    path=Path(ref['path']).resolve()
    if meter.auth['scope']=='SYNTHETIC_FIXTURE_ONLY' and not path.is_relative_to(Path(meter.work).resolve()):
        raise ValueError('synthetic loader cannot open authentic payload')
    if meter.auth['scope'] not in ('SYNTHETIC_FIXTURE_ONLY','OWNER_APPROVED_PHASE_C'):
        raise ValueError('Phase C payload authority required')
    return meter.authenticate(ref,root)


def load_planning(ref,root,meter,scenario,policy,*,model_available_at,calibration_available_at):
    path=_input_path(ref,root,meter)
    # Refuse larger input before decoding a JSON list into memory.
    if path.stat().st_size>8*1024**2:raise ValueError('planning projection byte ceiling')
    if meter.auth['scope']=='OWNER_APPROVED_PHASE_C':meter.reserve('forecast_bytes',path.stat().st_size)
    rows=json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(rows,list) or len(rows)>4800:raise ValueError('bounded planning cells required')
    meter.reserve('forecast_cells',len(rows));meter.reserve('derived_rows',4*len(rows))
    for row in rows:
        for field in ('origin_utc','target_start','target_end','fit_cutoff_utc','max_feature_bucket_end','forecast_origin_utc'):
            if isinstance(row.get(field),str):row[field]=datetime.fromisoformat(row[field])
    return planning_from_rows(scenario,policy,rows,ref['sha256'],model_available_at=model_available_at,
                              calibration_available_at=calibration_available_at)


def load_candidates(ref,root,meter,*,expected_rows):
    if type(expected_rows) is not int or not 0<=expected_rows<=20000:raise ValueError('admission input cap')
    path=_input_path(ref,root,meter)
    if meter.auth['scope']=='OWNER_APPROVED_PHASE_C':meter.reserve('candidate_bytes',path.stat().st_size)
    meter.reserve('synthetic_trip_records' if meter.auth['scope']=='SYNTHETIC_FIXTURE_ONLY' else 'candidate_rows',expected_rows)
    meter.reserve('derived_rows',4*expected_rows)
    rows=[]
    with pq.ParquetFile(path) as source:
        if source.metadata.num_rows!=expected_rows:raise ValueError('candidate metadata differs')
        for batch in source.iter_batches(batch_size=4096,columns=FIELDS,use_threads=False):
            if len(rows)+batch.num_rows>expected_rows:raise ValueError('candidate population exceeds reservation')
            rows.extend(batch.to_pylist())
    if len(rows)!=expected_rows or len({r['record_index'] for r in rows})!=expected_rows:
        raise ValueError('candidate occurrence reconciliation differs')
    return rows


def evaluate_zone(inputs,frozen,trips,source,**kwargs):
    if freeze_reference(inputs,frozen['plans']['NO_MOVE'])!=frozen['reference']:
        raise ValueError('frozen evaluation reference differs')
    validate_zone(inputs,frozen['reference'],frozen['plans']['OPTIMIZED'])
    # The accepted evaluator independently verifies paired populations and event ledgers.
    evaluation=evaluate_frozen(inputs,frozen,trips,source,**kwargs)
    policies=evaluation['policies'];baseline=policies['NO_MOVE']
    before=node_metrics(inputs.scenario.capacities,baseline['result']['ledger'])
    conditions=dict(planning_hash=inputs.planning_hash,offered_population_hash=baseline['offered_population_hash'],
                    source_hash=contract_hash(source.payload()),window=contract_hash([inputs.scenario.origin.isoformat(),inputs.scenario.end.isoformat()]))
    qualifiers={}
    for name in ('HEURISTIC','OPTIMIZED'):
        candidate=policies[name]
        if candidate['base_planning_hash']!=inputs.planning_hash:raise ValueError('evaluation planning conditions differ')
        after=node_metrics(inputs.scenario.capacities,candidate['result']['ledger'])
        qualifiers[name]=assess_outcomes(before,after,conditions,
            {**conditions,'offered_population_hash':candidate['offered_population_hash']},expected_nodes=inputs.scenario.capacities)
    return dict(**evaluation,retrospective_no_worsening=qualifiers)


def assess_outcomes(before,after,before_conditions,after_conditions,*,expected_nodes):
    required={'planning_hash','offered_population_hash','source_hash','window'}
    if (set(before_conditions)!=required or before_conditions!=after_conditions
            or any(not isinstance(v,str) or not v for v in before_conditions.values())):
        raise ValueError('matching comparison conditions required')
    if set(before)!=set(expected_nodes) or set(after)!=set(expected_nodes):
        raise ValueError('complete declared station populations required')
    result=retrospective_assessment(before,after)
    return dict(**result,message='This tested move qualifies retrospectively.' if result['qualifies']
                else 'This tested move fails the no-worsening criterion.',
        denominators={n:{field:dict(before=before[n].get(field),after=after[n].get(field))
            for field in ('offered_departures','offered_returns','attempted_returns','suppressed_returns')} for n in before})


def freeze_zone_collection(work,cases,*,check=lambda:None):
    """Commit all case plans before a controller is allowed to retrieve candidate events."""
    work=Path(work).resolve()
    if len(cases)!=3 or len({p.scenario.scenario_id for p in cases})!=3:
        raise ValueError('three distinct predeclared cases required')
    if work.exists() and any(work.iterdir()):raise ValueError('unfinished/existing collection requires explicit recovery')
    work.mkdir(parents=True,exist_ok=True)
    state=dict(case_hashes=[p.planning_hash for p in cases],plans=[])
    save_json(work/'intent.json',state)
    for index,inputs in enumerate(cases):
        state['plans'].append(freeze_zone_plans(work/f'case_{index}',inputs,check=check))
        save_json(work/'descriptor.json',state)
    save_json(work/'manifest.json',dict(**state,status='ALL_ZONE_PLANS_FROZEN'))
    return pin(work/'manifest.json',check)


def load_phase_c_candidates(ref,root,meter,*,collection,cases,expected_rows):
    state=checked_json(collection,root,meter.check if hasattr(meter,'check') else lambda:None)
    if (state.get('status')!='ALL_ZONE_PLANS_FROZEN' or len(cases)!=3
            or state.get('case_hashes')!=[p.planning_hash for p in cases] or len(state.get('plans',[]))!=3):
        raise ValueError('all predeclared plans must freeze before evaluation input')
    for plan,inputs in zip(state['plans'],cases,strict=True):
        read_zone_plans(plan,root,inputs,check=meter.check if hasattr(meter,'check') else lambda:None)
    return load_candidates(ref,root,meter,expected_rows=expected_rows)
