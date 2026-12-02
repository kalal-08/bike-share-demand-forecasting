"""Freeze forecast-only plans before evaluating an identical recorded event population."""

from dataclasses import replace
from datetime import datetime,timedelta
import hashlib
import importlib.metadata
import math
import os
from pathlib import Path
import time

import psutil

from scripts.stage0_snapshot import save_json
from src.v2.contracts.optimization import PlanningInputs
from src.v2.data.collections import _safe
from src.v2.data.station_history import utc_instant
from src.v2.data.station_hour import contract_hash
from src.v2.operations.artifacts import checked_json,pin,_write_once
from src.v2.operations.optimizer import solve
from src.v2.operations.heuristic import heuristic,no_move
from src.v2.operations.validation import validate_transfers,validate_replay
from src.v2.operations.events import admit_trips
from src.v2.operations.simulation import replay


def planning_from_rows(scenario,policy,rows,forecast_hash,*,model_available_at,calibration_available_at):
    if utc_instant(model_available_at)>scenario.origin or utc_instant(calibration_available_at)>scenario.origin:
        raise ValueError('model/calibration unavailable at origin')
    allowed={'source_station_id','direction','origin_utc','lead','target_start','target_end','point','status',
        'fit_cutoff_utc','feature_eligible','max_feature_bucket_end','lower','upper','calibration_n','nominal_coverage',
        'forecast_origin_utc','model_hash','data_hash','collection_hash','cohort_hash','feature_contract_hash'}
    counts={d:{n:[None]*24 for n in scenario.capacities} for d in ('departures','arrivals')};seen=set()
    for row in rows:
        if set(row)-allowed:raise ValueError('evaluation or unknown fields forbidden in planning')
        n=row['source_station_id'];d=row['direction'];h=row['lead']
        if n not in scenario.capacities or d not in counts or type(h) is not int or not 1<=h<=24 or (n,d,h) in seen:
            raise ValueError('TRAJECTORY_INCOMPLETE or duplicate/unknown key')
        if (row['origin_utc']!=scenario.origin or row['target_start']!=scenario.origin+timedelta(hours=h-1)
                or row['target_end']!=scenario.origin+timedelta(hours=h) or row['status']!='AVAILABLE'
                or row.get('feature_eligible')!=True or utc_instant(row['fit_cutoff_utc'])>scenario.origin
                or utc_instant(row['max_feature_bucket_end'])>scenario.origin):raise ValueError('origin-safe forecast unavailable')
        point=row['point'];lower=row.get('lower');upper=row.get('upper')
        if (any(not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) for v in (point,lower,upper))
                or not 0<=lower<=point<=upper or row.get('nominal_coverage')!=.8
                or type(row.get('calibration_n')) is not int or row['calibration_n']<1000):
            raise ValueError('supported 80% interval unavailable')
        counts[d][n][h-1]=point;seen.add((n,d,h))
    if len(seen)!=48*len(scenario.capacities):raise ValueError('TRAJECTORY_INCOMPLETE')
    return PlanningInputs(scenario,counts['departures'],counts['arrivals'],policy,forecast_hash)


def _implementation():
    paths=[Path(__file__),Path(__file__).with_name('optimizer.py'),Path(__file__).with_name('heuristic.py'),
        Path(__file__).with_name('validation.py'),Path(__file__).parent.parent/'contracts/optimization.py']
    return contract_hash(dict(files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        ortools=importlib.metadata.version('ortools')))


def read_frozen(ref,root,inputs,*,check=lambda:None):
    manifest=checked_json(ref,root,check)
    if manifest['status']!='ACCEPTED_FROZEN_PLANS' or manifest['planning_hash']!=inputs.planning_hash:
        raise ValueError('immutable planning identity differs')
    plans={name:checked_json(p,Path(ref['path']).parent,check) for name,p in manifest['plans'].items()}
    if set(plans)!={'NO_MOVE','HEURISTIC','OPTIMIZED'}:raise ValueError('policy coverage incomplete')
    _validate_policy_names(inputs,plans)
    return dict(manifest=ref,planning_hash=inputs.planning_hash,plans=plans)


def _validate_policy_names(inputs,plans):
    if set(plans)!={'NO_MOVE','HEURISTIC','OPTIMIZED'}:raise ValueError('policy coverage differs')
    for name,result in plans.items():
        if result.get('policy_id')!=name or name=='NO_MOVE' and result.get('transfers')!=[]:
            raise ValueError('policy identity or no-move semantics differ')
        validate_transfers(inputs,result)


def recover_planner_lock(work,inputs):
    """Retire only a dead, input/version-matched lease; retain every native checkpoint."""
    import json
    work=_safe(Path(work).absolute(),Path(work).absolute().parent)
    owner=json.loads((work/'writer.lock').read_text(encoding='utf-8'))
    state=json.loads((work/'descriptor.json').read_text(encoding='utf-8'))
    expected=contract_hash([inputs.planning_hash,_implementation()])
    if (owner.get('input_key')!=expected or state.get('input_key')!=expected
            or type(owner.get('pid')) is not int or not isinstance(owner.get('created'),(int,float))):
        raise ValueError('unknown planner lock owner')
    try:
        if psutil.Process(owner['pid']).create_time()==owner['created']:raise ValueError('live planner owner')
    except psutil.NoSuchProcess:pass
    (work/'writer.lock').rename(work/f'recovered_owner_{time.time_ns()}.json')


def freeze_plans(work,inputs,*,resume=False,check=lambda:None):
    work=_safe(Path(work).absolute(),Path(work).absolute().parent);key=contract_hash([inputs.planning_hash,_implementation()])
    manifest=work/'manifest.json';descriptor=work/'descriptor.json'
    if manifest.exists():
        ref=pin(manifest,check);loaded=checked_json(ref,work,check)
        if loaded['input_key']!=key:raise ValueError('immutable planner version differs')
        read_frozen(ref,work,inputs,check=check);return ref
    work.mkdir(parents=True,exist_ok=True);lease=work/'writer.lock'
    with lease.open('x') as stream:
        import json
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=key),stream);stream.flush();os.fsync(stream.fileno())
    try:
        if descriptor.exists():
            if not resume:raise ValueError('unfinished plan requires explicit checkpoint recovery')
            state=checked_json(pin(descriptor,check),work,check)
            if state['input_key']!=key:raise ValueError('immutable planner version differs')
        else:
            if any(work.glob('*.json')):raise ValueError('unknown planning candidate')
            state=dict(input_key=key,planning_hash=inputs.planning_hash,plans={},solver_version=importlib.metadata.version('ortools'))
            save_json(descriptor,state);_write_once(work/'planning.json',inputs.payload())
            state['planning_input']=pin(work/'planning.json',check);save_json(descriptor,state)
        checked_json(state['planning_input'],work,check)
        for name,planner in [('NO_MOVE',no_move),('HEURISTIC',heuristic),('OPTIMIZED',solve)]:
            check();path=work/(name+'.json')
            if path.exists():
                if name not in state['plans']:raise ValueError('uncheckpointed native result')
                result=checked_json(state['plans'][name],work,check)
            else:
                if name in state['plans']:raise ValueError('missing retained native result')
                result=planner(inputs)
                _write_once(path,result);state['plans'][name]=pin(path,check);save_json(descriptor,state)
            validate_transfers(inputs,result)
        _write_once(manifest,{**state,'status':'ACCEPTED_FROZEN_PLANS'})
        return pin(manifest,check)
    finally:lease.rename(work/f'owner_{time.time_ns()}.json')


def _timeline(scenario,result,policy):
    stock=dict(scenario.initial_stock);rows=result['ledger'];index=0;transit=inflow=outflow=0;timeline=[]
    for h in range(25):
        boundary=scenario.origin+timedelta(hours=h)
        while index<len(rows) and datetime.fromisoformat(rows[index]['timestamp_utc'])<boundary:
            row=rows[index];stock[row['node']]=row['stock_after'];transit=row['transit_after']
            inflow=row['external_in_after'];outflow=row['external_out_after'];index+=1
        if sum(stock.values())+transit!=sum(scenario.initial_stock.values())+inflow-outflow:raise ValueError('timeline conservation')
        for n,value in stock.items():timeline.append(dict(node=n,policy=policy,lead=h,sample_at_utc=boundary.isoformat(),
            sample_rule='EVENT_TIME_STRICTLY_BEFORE_BOUNDARY; h0 POST_TRANSFER_BEFORE_EVENTS',stock=value,
            internal_transit=transit,regional_external_in=inflow,regional_external_out=outflow))
    return timeline


def evaluate_frozen(inputs,frozen,trips,source,*,completed=None,before_replay=None,checkpoint=None):
    if frozen['planning_hash']!=inputs.planning_hash:raise ValueError('planning/evaluation lineage differs')
    _validate_policy_names(inputs,frozen['plans'])
    trips=tuple(trips);base=admit_trips(inputs.scenario,trips,source)
    population=contract_hash(dict(events=[e.payload() for e in base.events],dispositions=list(base.dispositions),source=source.payload()))
    policies={};completed=completed or {}
    if set(completed)-set(frozen['plans']):raise ValueError('unknown completed policy')
    for name,plan in frozen['plans'].items():
        transfer_proof=validate_transfers(inputs,plan)
        post=replace(inputs.scenario,scenario_id=inputs.scenario.scenario_id+'_post_'+plan['plan_hash'][:12],initial_stock=plan['post_stock'])
        admitted=admit_trips(post,trips,source)
        if admitted.report!=base.report or [e.payload() for e in admitted.events]!=[e.payload() for e in base.events]:
            raise ValueError('paired offered population differs')
        if name in completed:
            saved=completed[name];result=saved['result']
            if (saved['base_planning_hash']!=inputs.planning_hash or saved['transfer_plan_hash']!=plan['plan_hash']
                    or saved['offered_population_hash']!=population or saved['post_stock_hash']!=contract_hash(plan['post_stock'])
                    or saved['evaluation_hash']!=contract_hash([plan['plan_hash'],population,result])
                    or saved['inventory_timeline']!=_timeline(post,result,name)):
                raise ValueError('completed policy checkpoint differs')
            validate_replay(post,admitted,result);policies[name]=saved;continue
        if before_replay:before_replay(name,len(admitted.events))
        result=replay(post,admitted,max_events=40000);validation=validate_replay(post,admitted,result)
        policies[name]=dict(base_planning_hash=inputs.planning_hash,transfer_plan_hash=plan['plan_hash'],
            post_stock_hash=contract_hash(plan['post_stock']),offered_population_hash=population,
            evaluation_hash=contract_hash([plan['plan_hash'],population,result]),result=result,validation=validation,
            transfer_validation=transfer_proof,inventory_timeline=_timeline(post,result,name))
        if checkpoint:checkpoint(name,policies[name])
    baseline=policies['NO_MOVE']['result']['summary']
    deltas={name:{metric:value['result']['summary'][metric]-baseline[metric] for metric in ('rejected_departures','full_dock_returns')}
        for name,value in policies.items()}
    return dict(planning_hash=inputs.planning_hash,offered_population_hash=population,source_scope=source.payload(),
        admission=base.report,policies=policies,paired_deltas_vs_no_move=deltas,inventory='SYNTHETIC',
        calendar_coverage='NOT_VERIFIED',physical_identity='NOT_VERIFIED')
