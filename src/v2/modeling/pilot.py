"""One explicitly granted two-day resource pilot, never full model selection."""

import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import time

import joblib
import numpy as np
import pandas as pd
import psutil
import pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits

from scripts.stage0_snapshot import save_json
from src.v2.data.verification import reserve_phase
from src.v2.modeling.artifacts import publish_bundle, read_bundle
from src.v2.modeling.consumer import ConsumerGuard, read_collection
from src.v2.modeling.evaluate import matched_metrics
from src.v2.modeling.models import KEYS, fit_model, predict_trajectory

BASELINES=('persistence','utc_day','utc_week','recent_average')


def revision():
    return dict(code={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')},
        runtime=dict(python=platform.python_version(),**{n:importlib.metadata.version(n)
            for n in ('scikit-learn','numpy','pandas','pyarrow','joblib')}))


def normalize_projection(frame):
    """The baseline and origin-feature copies must agree before retaining one."""
    if 'recent_average_x' in frame and 'recent_average_y' in frame:
        left,right=frame['recent_average_x'],frame['recent_average_y']
        if not (left.eq(right) | (left.isna() & right.isna())).all():
            raise ValueError('baseline and feature recent averages differ')
        frame=frame.rename(columns={'recent_average_x':'recent_average'}).drop(columns='recent_average_y')
    return frame


def run_pilot(root):
    guard=ConsumerGuard(root);root=guard.path
    expected=guard.auth.get('execution_revision'); effective=revision()
    if expected!=effective and (root/'execution_revision_amendment.json').exists():
        amendment=json.loads((root/'execution_revision_amendment.json').read_text())
        changed={k for k in expected['code'] if expected['code'][k]!=effective['code'].get(k)}
        if (amendment['original']!=expected or amendment['revised']!=effective or changed!={'pilot.py'}
                or set(expected['code'])!=set(effective['code']) or expected['runtime']!=effective['runtime']):
            raise ValueError('unsupported execution revision amendment')
        guard.authenticate(amendment['source_checkpoint'],root)
    elif expected!=effective:
        raise ValueError('pilot frozen code/runtime differs')
    if guard.auth.get('purpose')!='STAGE4_GRANT_A':
        raise ValueError('pilot purpose or frozen code/runtime differs')
    policy=guard.auth['pilot_policy']; features=tuple(policy['features'])
    cutoff=pd.Timestamp(policy['fit_cutoff']); train_start=pd.Timestamp(policy['train_start'])
    score_start=pd.Timestamp(policy['score_start']);score_end=pd.Timestamp(policy['score_end'])
    if not train_start<cutoff<=score_start<score_end or not 0<policy['max_iter']<=50 or not 1<policy['max_leaf_nodes']<=15:
        raise ValueError('invalid bounded pilot policy')
    lease=root/'pilot.lock'
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),grant=guard.budget['authorization_sha256']),stream)
        stream.flush();os.fsync(stream.fileno())
    timings={};started=time.monotonic()
    try:
        guard.start()
        receipt=root/'pilot_receipt.json'
        if receipt.exists():
            result=json.loads(receipt.read_text());read_bundle(guard,result['accepted'])
            return result
        frozen=root/'executed_revision.json'
        if frozen.exists():
            if json.loads(frozen.read_text())!=guard.auth['execution_revision']: raise ValueError('executed revision differs')
        else:
            save_json(frozen,guard.auth['execution_revision'])
            snapshots=root/'executed_code';snapshots.mkdir()
            for file in Path(__file__).parent.glob('*.py'): (snapshots/file.name).write_bytes(file.read_bytes())
        descriptor=root/'joined_descriptor.json';joined=root/'joined.parquet'
        phase=time.monotonic()
        if descriptor.exists():
            pin=json.loads(descriptor.read_text())['output'];guard.authenticate(pin,root)
            frame=pd.read_parquet(joined);guard.reserve('derived_rows',len(frame))
        else:
            # An interrupted, uncheckpointed source pass cannot silently become a second attempt.
            intent=root/'source_read_intent.json'
            if intent.exists() or joined.exists(): raise ValueError('uncheckpointed source attempt requires review')
            collection=json.loads(guard.authenticate(guard.auth['collection'],Path(guard.auth['input_root'])).read_text())
            planned_rows=planned_bytes=0
            for member_name in guard.auth['members']:
                member=collection['members'][member_name]
                local=Path(guard.auth['input_root'])/member_name
                manifest=json.loads(guard.authenticate(member['output'],local).read_text())
                for name in ('features.parquet','leads.parquet'):
                    file=guard.authenticate(manifest['outputs'][name],local)
                    with pq.ParquetFile(file) as parquet: planned_rows+=parquet.metadata.num_rows
                    planned_bytes+=file.stat().st_size
            if (planned_rows!=guard.auth['expected_source_rows'] or planned_rows>guard.limits['input_rows']
                    or planned_bytes>guard.limits['input_bytes']):
                raise ValueError('planned physical reads do not fit the approved grant')
            reserve_phase(guard,output_bytes=guard.limits['input_rows']*512)
            save_json(intent,dict(collection=guard.auth['collection'],members=guard.auth['members']))
            historical=[x for x in features if x not in {'lead','target_local_hour','target_local_weekday','target_utc_offset_seconds'}]
            feature_columns=list(dict.fromkeys(KEYS[:-1]+['max_feature_bucket_end','feature_eligible']+historical))
            lead_columns=list(dict.fromkeys(KEYS+['target_start','target_end','label','target_definition_version']+
                list(BASELINES)+[x for x in features if x not in historical]))
            frames={}
            for name,columns in [('features.parquet',feature_columns),('leads.parquet',lead_columns)]:
                chunks=[batch.select(columns).to_pandas() for batch in read_collection(guard,name)]
                frames[name]=pd.concat(chunks,ignore_index=True)
            frame=frames['leads.parquet'].merge(frames['features.parquet'],on=KEYS[:-1],how='left',validate='many_to_one')
            if len(frame)!=len(frames['leads.parquet']) or frame['max_feature_bucket_end'].isna().any():
                raise ValueError('feature/lead projection does not reconcile')
            if not frame['target_definition_version'].eq('SOURCE_SNAPSHOT_RECORDED_IDS_V1').all():
                raise ValueError('research target differs')
            if set(frame.source_station_id)!=set(guard.auth['expected_ids']):
                raise ValueError('pilot cohort differs from its frozen source IDs')
            frame=normalize_projection(frame)
            guard.reserve('derived_rows',len(frame));frame.to_parquet(joined,index=False)
            save_json(descriptor,dict(output=guard.pin(joined),rows=len(frame)))
            del frames,chunks
        frame=normalize_projection(frame)
        timings['source_projection_seconds']=time.monotonic()-phase
        work=root/'pilot_v1';work.mkdir(exist_ok=True);predictions=[];fit_stats=[]
        for direction in ('arrivals','departures'):
            phase=time.monotonic();checkpoint=root/(direction+'_fit.json');model_path=work/(direction+'.joblib')
            training=frame.loc[frame.direction.eq(direction) & frame.origin_utc.ge(train_start)
                & frame.origin_utc.lt(cutoff) & frame.target_end.le(cutoff) & frame.label.notna()
                & frame.feature_eligible.eq(True)].copy()
            if training.empty or training.label.sum()<=0:
                raise ValueError('UNFIT_POISSON_ZERO_LABEL_SUM_OR_EMPTY')
            if not np.isfinite(training[list(features)].to_numpy(dtype=float)).all():
                raise ValueError('invalid eligible training features')
            # Sampling depends only on mature training keys, not label magnitude or validation activity.
            training['_sample_hash']=pd.util.hash_pandas_object(training[KEYS],index=False)
            training=training.sort_values(['_sample_hash',*KEYS]).head(policy['max_train_per_direction'])
            selected_key_hash=hashlib.sha256(pd.util.hash_pandas_object(training[KEYS],index=False).values.tobytes()).hexdigest()
            if checkpoint.exists():
                state=json.loads(checkpoint.read_text());guard.authenticate(state['model'],root)
                if state['selected_key_hash']!=selected_key_hash: raise ValueError('training sample differs')
                model=joblib.load(model_path)
            else:
                if model_path.exists(): raise ValueError('uncheckpointed model cannot be silently refitted')
                reserve_phase(guard,output_bytes=32*1024**2)
                guard.reserve('model_fits',1);guard.reserve('training_rows',len(training))
                estimator=HistGradientBoostingRegressor(loss='poisson',max_iter=policy['max_iter'],
                    max_leaf_nodes=policy['max_leaf_nodes'],random_state=policy['seed'],early_stopping=False)
                with threadpool_limits(limits=2):
                    model=fit_model(training,estimator,features,cutoff,direction,max_rows=policy['max_train_per_direction'])
                joblib.dump(model,model_path)
                state=dict(model=guard.pin(model_path),selected_key_hash=selected_key_hash,training_rows=len(training),
                    fit_seconds=time.monotonic()-phase,matrix_upper_bound_bytes=len(training)*(len(model['station_categories'])+len(features))*8)
                save_json(checkpoint,state)
            fit_stats.append(dict(direction=direction,**state))
            scoring=frame.loc[frame.direction.eq(direction)&frame.origin_utc.ge(score_start)&frame.origin_utc.lt(score_end)]
            predpath=work/(direction+'_predictions.parquet');predref=root/(direction+'_prediction.json')
            if predref.exists():
                guard.authenticate(json.loads(predref.read_text())['output'],root);predicted=pd.read_parquet(predpath)
            else:
                if predpath.exists(): raise ValueError('uncheckpointed predictions require review')
                guard.reserve('prediction_rows',len(scoring));reserve_phase(guard,output_bytes=len(scoring)*1024)
                with threadpool_limits(limits=2): predicted=predict_trajectory(model,scoring)
                predicted.to_parquet(predpath,index=False);save_json(predref,dict(output=guard.pin(predpath)))
            predictions.append(predicted);timings[direction+'_fit_and_predict_seconds']=time.monotonic()-phase
        scored=pd.concat(predictions,ignore_index=True)
        reference=frame[KEYS+['label',*BASELINES]]
        comparison=scored.merge(reference,on=KEYS,how='left',validate='one_to_one')
        guard.reserve('derived_rows',len(comparison));metrics=matched_metrics(comparison,('point',*BASELINES))
        metric_path=work/'metrics.json'
        if metric_path.exists():
            if json.loads(metric_path.read_text())!=metrics: raise ValueError('metric recovery differs')
        else: save_json(metric_path,metrics)
        outputs={p.name:p for p in work.iterdir() if p.suffix in {'.joblib','.parquet'} or p.name=='metrics.json'}
        accepted=publish_bundle(guard,'pilot_v1',outputs,dict(scope='RESOURCE_PILOT_NOT_MODEL_SELECTION',
            collection=guard.auth['collection'],policy=policy,revision=effective))
        read_bundle(guard,accepted)
        if revision()!=effective: raise ValueError('executed code changed')
        guard.check()
        result=dict(status='PASS_RESOURCE_PILOT_ONLY',accepted=accepted,prediction_rows=len(scored),
            available_predictions=int(scored.point.notna().sum()),fit_stats=fit_stats,metrics=metrics,
            phase_seconds=timings,execution_seconds=time.monotonic()-started,resources=guard.measurements(),
            counters=guard.budget['counters'],calibration_test_access=False,full_stage4_pass=False)
        save_json(receipt,result)
        return result
    except BaseException as exc:
        save_json(root/f'failed_pilot_{time.time_ns()}.json',dict(reason=str(exc),counters=guard.budget['counters']))
        raise
    finally:
        guard.stop();lease.rename(root/f'pilot_owner_{time.time_ns()}.json')
