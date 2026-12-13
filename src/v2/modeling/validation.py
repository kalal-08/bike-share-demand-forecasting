"""Rolling validation on retained projections; never reselect from holdout data."""

import json
import math

import duckdb
import joblib
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.modeling.evaluate import matched_metrics
from src.v2.modeling.fitting import fit_checkpoint
from src.v2.modeling.models import KEYS,predict_trajectory
from src.v2.modeling.pilot import BASELINES


def run_validation(guard, folds, features, config, priority):
    if set(priority)!=set((*BASELINES,'point')) or len(priority)!=5:
        raise ValueError('complete unique predeclared selection priority required')
    scope=contract_hash(dict(folds=folds,features=features,config=config,priority=priority))
    work=guard.path/'validation';work.mkdir(exist_ok=True)
    result_path=work/'selection.json'
    if result_path.exists():
        result=json.loads(result_path.read_text())
        if result['scope']!=scope: raise ValueError('validation selection scope differs')
        for pin in result['checkpoints']:
            state=json.loads(guard.authenticate(pin,guard.path).read_text())
            guard.authenticate(state['predictions'],guard.path)
        for pin in result['models']: guard.authenticate(pin,guard.path)
        return result
    with duckdb.connect(str(guard.path/'samples.duckdb'),read_only=True) as db:
        entries=db.execute('SELECT member,receipt FROM completed_members ORDER BY member').fetchall()
    models={}
    for fold in folds:
        for direction in ('arrivals','departures'):
            key=(fold['name'],direction)
            models[key]=fit_checkpoint(guard,fold['name']+'_'+direction,features,pd.Timestamp(fold['fit_cutoff']),direction,config)
    metrics=[];checkpoints=[]
    for member,record in entries:
        ref=json.loads(record)['validation']
        if ref is None: continue
        path=guard.authenticate(ref,guard.path);frame=pd.read_parquet(path);guard.reserve('derived_rows',len(frame))
        for fold in folds:
            subset=frame.loc[frame.origin_utc.ge(pd.Timestamp(fold['start']))&frame.origin_utc.lt(pd.Timestamp(fold['end']))]
            for direction in ('arrivals','departures'):
                data=subset.loc[subset.direction.eq(direction)]
                if data.empty: continue
                name=fold['name']+'_'+direction+'_'+member
                checkpoint=work/(name+'.json');output=work/(name+'.parquet');intent=work/(name+'_intent.json')
                if checkpoint.exists():
                    state=json.loads(checkpoint.read_text());guard.authenticate(state['predictions'],guard.path)
                    if state['scope']!=scope: raise ValueError('validation checkpoint differs')
                else:
                    if output.exists() or intent.exists(): raise ValueError('uncheckpointed validation prediction; reserve explicit recovery')
                    model_ref=models[(fold['name'],direction)]['model']
                    model=joblib.load(guard.authenticate(model_ref,guard.path))
                    reserve_phase(guard,output_bytes=len(data)*1024)
                    guard.reserve('prediction_rows',len(data));save_json(intent,dict(scope=scope,input=ref,model=model_ref))
                    with threadpool_limits(limits=2): predicted=predict_trajectory(model,data)
                    comparison=predicted.merge(data[KEYS+['label',*BASELINES]],on=KEYS,validate='one_to_one')
                    guard.reserve('derived_rows',len(comparison));summary=matched_metrics(comparison,('point',*BASELINES))
                    comparison.to_parquet(output,index=False)
                    state=dict(scope=scope,predictions=guard.pin(output),metrics=summary)
                    save_json(checkpoint,state)
                checkpoints.append(guard.pin(checkpoint));metrics.extend(state['metrics'])
    winners={};scores=[]
    for direction in ('arrivals','departures'):
        options=[];denominators=set()
        for predictor in priority:
            selected=[r for r in metrics if r['direction']==direction and r['predictor']==predictor]
            n=sum(r['n'] for r in selected);actual=math.fsum(r['sum_actual'] for r in selected)
            denominators.add((n,actual))
            score=math.fsum(r['absolute_error_sum'] for r in selected)/n if n else None
            scores.append(dict(direction=direction,predictor=predictor,n=n,sum_actual=actual,mae=score))
            if score is not None: options.append((score,priority.index(predictor),predictor))
        if len(denominators)!=1 or not options: raise ValueError('validation populations differ or have no eligible cells')
        winners[direction]=min(options)[2]
    result=dict(scope=scope,status='VALIDATION_SELECTION_ONLY',winners=winners,scores=scores,checkpoints=checkpoints,
                models=[state['model'] for state in models.values()])
    save_json(result_path,result)
    return result
