"""Sequential Stage 4 execution; candidate completion still requires acceptance audit."""

from datetime import timedelta
import json
import os
from pathlib import Path
import time

import pandas as pd
import psutil

from scripts.stage0_snapshot import save_json
from src.v2.data.verification import reserve_phase
from src.v2.forecasting.folds import TimeBlock
from src.v2.modeling.artifacts import publish_bundle,read_bundle
from src.v2.modeling.consumer import ConsumerGuard
from src.v2.modeling.controller import preflight_workload,freeze_decision
from src.v2.modeling.development import prepare_development
from src.v2.modeling.fitting import fit_checkpoint
from src.v2.modeling.intervals import calibrate_partitions,apply_intervals
from src.v2.modeling.materialization import materialize_holdout
from src.v2.modeling.pilot import revision,BASELINES
from src.v2.modeling.scoring import score_holdout
from src.v2.modeling.validation import run_validation

FEATURES=('lag_1','lag_24','lag_168','rolling_mean_24','rolling_mean_168','recent_average',
          'lead','target_local_hour','target_local_weekday','target_utc_offset_seconds')


def run_full(root, *, guard=None):
    guard = guard or ConsumerGuard(root)
    if guard.path != Path(root).resolve():
        raise ValueError('execution guard workspace differs')
    root=guard.path;auth=guard.auth;policy=auth['policy']
    if auth.get('recovery_scope'):
        receipt=root/'recovery_verified.json'
        if not receipt.exists():
            raise ValueError('authenticated recovery checkpoint required')
        state=json.loads(receipt.read_text())
        if (state.get('status')!='PASS_EXACT_MIGRATION'
                or state.get('authorization_sha256')!=guard.budget['authorization_sha256']):
            raise ValueError('recovery checkpoint receipt differs')
        guard.authenticate(state['database'],root)
    if auth.get('purpose')!='STAGE4_FULL_CONDITIONAL': raise ValueError('full Stage 4 authority required')
    blocks={b['role']:TimeBlock(b['role'],pd.Timestamp(b['start']),pd.Timestamp(b['end'])) for b in auth['evaluation']['blocks']}
    folds=auth['evaluation']['folds']
    hours=lambda role:int((blocks[role].end-blocks[role].start).total_seconds()//3600)
    preflight_workload(guard.limits,fold_count=len(folds),station_count=len(auth['stations']),
        validation_hours=hours('validation'),calibration_hours=hours('calibration'),test_hours=hours('test'),
        training_cap=policy['training_cap'],replacement_fits=policy['replacement_fits'],prediction_headroom=policy['prediction_headroom'])
    if auth['scope']!='SYNTHETIC_FIXTURE_ONLY':
        admission=json.loads((root/'admission_status.json').read_text())
        if admission['status']!='PREFLIGHT_PASS_FROZEN': raise ValueError('synthetic integration and preflight required')
        frozen=json.loads((root/'execution_frozen.json').read_text())
        if frozen['revision']!=revision() or frozen['authorization_sha256']!=guard.budget['authorization_sha256']:
            raise ValueError('frozen execution revision differs')
    lease=root/'full_stage.lock'
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),grant=guard.budget['authorization_sha256']),stream)
        stream.flush();os.fsync(stream.fileno())
    started=time.monotonic();decisions={};outputs={}
    def progress(phase,**details):
        guard.check();save_json(root/'full_progress.json',dict(phase=phase,elapsed_seconds=time.monotonic()-guard.started,counters=guard.budget['counters'],**details))
        print(phase,details,flush=True)
    try:
        guard.start();progress('DEVELOPMENT')
        specs=[(f['name']+'_'+d,d,pd.Timestamp(f['fit_cutoff'])) for f in folds for d in ('arrivals','departures')]
        cutoff=blocks['calibration'].start
        specs += [('final_'+d,d,cutoff) for d in ('arrivals','departures')]
        prepare_development(guard,specs,FEATURES,policy['training_cap'],blocks['validation'].start,blocks['validation'].end)
        progress('ROLLING_VALIDATION')
        config=dict(training_cap=policy['training_cap'],max_iter=policy['max_iter'],max_leaf_nodes=policy['max_leaf_nodes'],seed=policy['seed'])
        selection=run_validation(guard,folds,FEATURES,config,policy['tie_priority'])
        selection_ref=guard.pin(root/'validation/selection.json')
        decisions['selection']=freeze_decision(guard,'selection',dict(report=selection_ref,winners=selection['winners']),decisions)
        outputs['validation_selection.json']=root/'validation/selection.json'
        model_refs={}
        for direction,winner in selection['winners'].items():
            if winner=='point':
                state=fit_checkpoint(guard,'final_'+direction,FEATURES,cutoff,direction,config)
                model_refs[direction]=state['model'];outputs[direction+'_model.joblib']=state['model']['path']
        decisions['predictor']=freeze_decision(guard,'predictor',dict(winners=selection['winners'],models=model_refs,fit_cutoff=cutoff.isoformat()),decisions)
        return finish_holdout(guard,decisions,model_refs,selection,outputs,progress,started)
    except BaseException as exc:
        save_json(root/f'failed_full_{time.time_ns()}.json',dict(reason=str(exc),counters=guard.budget['counters']))
        raise
    finally:
        guard.stop();lease.rename(root/f'full_owner_{time.time_ns()}.json')


def finish_holdout(guard,decisions,model_refs,selection,outputs,progress,started):
    """Continue frozen holdouts without repeating development or fitting."""
    root=guard.path;auth=guard.auth;policy=auth["policy"]
    blocks={b["role"]:TimeBlock(b["role"],pd.Timestamp(b["start"]),pd.Timestamp(b["end"])) for b in auth["evaluation"]["blocks"]}
    scored_refs=[]
    for role in ('calibration','test'):
        if role=='test':
            calibration=calibrate_partitions(guard,scored_refs,blocks['calibration'],decisions,policy['calibration_support'])
            if calibration['status']!='AVAILABLE': raise ValueError('INSUFFICIENT_CALIBRATION: required practical support or rank failed')
            cal_ref=guard.pin(root/'calibration/summary.json');outputs['calibration.json']=root/'calibration/summary.json'
            for i,pin in enumerate(scored_refs): outputs[f'calibration_input_{i:04d}.parquet']=pin['path']
            for key,pin in calibration['group_receipts'].items(): outputs['calibration_group_'+key+'.json']=pin['path']
            decisions['calibration']=freeze_decision(guard,'calibration',dict(calibration=cal_ref),decisions)
            decisions['test_intent']=freeze_decision(guard,'test_intent',dict(block=auth['evaluation']['blocks'][-1],winners=selection['winners'],calibration=cal_ref),decisions)
        block=blocks[role];cursor=block.start;count=0
        while cursor<block.end:
            end=min(cursor+timedelta(hours=24),block.end)
            ref=materialize_holdout(guard,cursor,end,block,decisions)
            predicted=score_holdout(guard,ref,block,decisions,selection['winners'],model_refs)
            if role=='calibration': scored_refs.append(predicted)
            else:
                final_dir=root/'test_exports';final_dir.mkdir(exist_ok=True)
                name=cursor.strftime('%Y%m%dT%H')+'.parquet';output=final_dir/name;checkpoint=final_dir/(name+'.json')
                if checkpoint.exists():
                    pin=json.loads(checkpoint.read_text())['output'];guard.authenticate(pin,root)
                else:
                    if output.exists(): raise ValueError('uncheckpointed test export; do not silently rebuild')
                    data=pd.read_parquet(guard.authenticate(predicted,root));guard.reserve('derived_rows',len(data))
                    enriched=apply_intervals(data,calibration)
                    reserve_phase(guard,output_bytes=len(data)*1024)
                    enriched.to_parquet(output,index=False);pin=guard.pin(output)
                    save_json(checkpoint,dict(output=pin,input=predicted))
                outputs['test_'+name]=output
            count+=1;progress(role.upper(),completed_partitions=count)
            cursor=end
    for key,pin in decisions.items():outputs['decision_'+key+'.json']=pin['path']
    progress('CANDIDATE_PUBLICATION')
    ref=publish_bundle(guard,'candidate_v1',outputs,dict(scope='FULL_STAGE4_CANDIDATE_NOT_ACCEPTED',
        collection=auth['collection'],stage2=auth['stage2_manifest'],cohort=auth['cohort'],policy=policy,decisions=decisions))
    read_bundle(guard,ref)
    result=dict(status='COMPLETE_CANDIDATE_PENDING_ACCEPTANCE',candidate=ref,decisions=decisions,
        winners=selection['winners'],resources=guard.measurements(),execution_seconds=time.monotonic()-started,counters=guard.budget['counters'])
    save_json(root/'full_candidate_receipt.json',result);progress('COMPLETE_CANDIDATE_PENDING_ACCEPTANCE')
    return result
