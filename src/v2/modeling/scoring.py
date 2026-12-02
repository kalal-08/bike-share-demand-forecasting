"""Issue frozen-winner trajectories from owned, authenticated holdout projections."""

import json

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.modeling.controller import authenticate_holdout_decisions
from src.v2.modeling.models import KEYS,predict_trajectory
from src.v2.modeling.pilot import BASELINES


def score_holdout(guard, ref, block, decisions, winners, model_refs):
    frozen=authenticate_holdout_decisions(guard,block.role,decisions)
    if set(winners)!={'arrivals','departures'} or any(v not in (*BASELINES,'point') for v in winners.values()):
        raise ValueError('two frozen direction winners required')
    scope=contract_hash(dict(input=ref,role=block.role,decisions=frozen,winners=winners,models=model_refs))
    work=guard.path/'holdout_predictions';work.mkdir(exist_ok=True)
    name=block.role+'_'+scope[:24];descriptor=work/(name+'.json');output=work/(name+'.parquet');intent=work/(name+'_intent.json')
    if descriptor.exists():
        state=json.loads(descriptor.read_text());guard.authenticate(state['output'],guard.path)
        if state['scope']!=scope: raise ValueError('holdout scoring checkpoint differs')
        return state['output']
    if output.exists() or intent.exists(): raise ValueError('uncheckpointed holdout prediction; explicit recovery required')
    frame=pd.read_parquet(guard.authenticate(ref,guard.path));guard.reserve('derived_rows',len(frame))
    if not frame.origin_utc.ge(block.start).all() or not frame.origin_utc.lt(block.end).all():
        raise ValueError('prediction origin outside frozen block')
    if frame.duplicated(KEYS).any() or not frame.groupby(KEYS[:-1]).size().eq(24).all():
        raise ValueError('FORECAST_MODEL_INCOMPLETE')
    reserve_phase(guard,output_bytes=len(frame)*1024);guard.reserve('prediction_rows',len(frame))
    save_json(intent,dict(scope=scope,input=ref,winners=winners,models=model_refs))
    results=[]
    for direction in ('arrivals','departures'):
        data=frame.loc[frame.direction.eq(direction)].copy();winner=winners[direction]
        if winner=='point':
            model=joblib.load(guard.authenticate(model_refs[direction],guard.path))
            with threadpool_limits(limits=2): predicted=predict_trajectory(model,data)
            point=predicted['point'].to_numpy();cutoff=model['fit_cutoff']
        else:
            point=data[winner].to_numpy(dtype=float);cutoff=pd.NaT
        if np.isinf(point).any() or (np.isfinite(point)&(point<0)).any():
            raise ValueError('invalid nonnegative frozen prediction')
        data['point']=point;data['selected_predictor']=winner;data['fit_cutoff_utc']=cutoff
        data['prediction_status']=np.where(data.point.notna(),'AVAILABLE','FORECAST_FEATURES_INELIGIBLE')
        complete=data.point.notna().groupby([data[k] for k in KEYS[:-1]]).transform('all')
        data['trajectory_status']=np.where(complete,'COMPLETE','TRAJECTORY_INCOMPLETE')
        results.append(data)
    scored=pd.concat(results,ignore_index=True);scored.to_parquet(output,index=False)
    pin=guard.pin(output);save_json(descriptor,dict(scope=scope,output=pin,rows=len(scored)))
    return pin
