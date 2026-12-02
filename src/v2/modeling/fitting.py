"""Direction/fold fits from durable bounded samples with fail-closed reuse."""

import hashlib
import json
import re
import time

import duckdb
import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.modeling.models import KEYS,fit_model


def fit_checkpoint(guard, table, features, cutoff, direction, config):
    if not re.fullmatch('[a-z][a-z0-9_]*',table): raise ValueError('invalid training table')
    scope=contract_hash(dict(table=table,features=features,cutoff=cutoff.isoformat(),direction=direction,config=config))
    work=guard.path/'models';work.mkdir(exist_ok=True)
    receipt=work/(table+'.json');path=work/(table+'.joblib');intent=work/(table+'_intent.json')
    if receipt.exists():
        state=json.loads(receipt.read_text())
        if state['scope']!=scope: raise ValueError('fit checkpoint policy differs')
        guard.authenticate(state['model'],guard.path)
        return state
    if intent.exists() or path.exists():
        raise ValueError('uncheckpointed fit requires explicit replacement attempt; never refit silently')
    with duckdb.connect(str(guard.path/'samples.duckdb'),read_only=True) as db:
        db.execute("SET TimeZone='UTC'")
        count=db.execute('SELECT count(*) FROM '+table).fetchone()[0]
        if not 0<count<=config['training_cap']: raise ValueError('training sample exceeds approved capacity')
        guard.reserve('derived_rows',count)
        training=db.execute('SELECT * FROM '+table+' ORDER BY '+','.join(KEYS)).fetchdf()
    keyhash=hashlib.sha256(pd.util.hash_pandas_object(training[KEYS],index=False).values.tobytes()).hexdigest()
    if training.label.sum()<=0: raise ValueError('UNFIT_POISSON_ZERO_LABEL_SUM')
    reserve_phase(guard,output_bytes=32*1024**2)
    guard.reserve('model_fits',1);guard.reserve('training_rows',len(training))
    save_json(intent,dict(scope=scope,selected_key_hash=keyhash,rows=len(training)))
    started=time.monotonic()
    estimator=HistGradientBoostingRegressor(loss='poisson',max_iter=config['max_iter'],
        max_leaf_nodes=config['max_leaf_nodes'],random_state=config['seed'],early_stopping=False)
    with threadpool_limits(limits=2):
        model=fit_model(training,estimator,features,cutoff,direction,max_rows=config['training_cap'])
    joblib.dump(model,path)
    state=dict(scope=scope,model=guard.pin(path),selected_key_hash=keyhash,training_rows=len(training),
        fit_cutoff=cutoff.isoformat(),direction=direction,fit_seconds=time.monotonic()-started)
    save_json(receipt,state)
    return state
