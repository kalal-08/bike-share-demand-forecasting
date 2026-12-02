import json

import duckdb
import pandas as pd
import pytest
from pathlib import Path

from scripts.stage0_snapshot import save_json
from src.v2.modeling.consumer import ConsumerGuard
from test_model_contract import rows
from test_stage4_consumer import setup_collection


def test_validation_uses_cached_inputs_and_recovers_without_refits_or_predictions(tmp_path):
    from src.v2.modeling.validation import run_validation
    _,consumer,auth=setup_collection(tmp_path)
    auth['limits'].update(model_fits=2,training_rows=100,prediction_rows=48)
    save_json(consumer/'authorization.json',auth);g=ConsumerGuard(consumer)
    data=rows();parts=[]
    with duckdb.connect(str(consumer/'samples.duckdb')) as db:
        for direction in ['arrivals','departures']:
            x=data.copy();x['direction']=direction;db.register('input',x)
            db.execute('CREATE TABLE v1_'+direction+' AS SELECT * FROM input');parts.append(x)
        frame=pd.concat(parts,ignore_index=True)
        for column in ['origin_utc','target_start','target_end','max_feature_bucket_end']:frame[column]+=pd.Timedelta(days=3)
        for name in ['persistence','utc_day','utc_week','recent_average']:frame[name]=0.
        path=consumer/'validation.parquet';frame.to_parquet(path,index=False)
        db.execute('CREATE TABLE completed_members(member VARCHAR,scope VARCHAR,receipt VARCHAR)')
        db.execute('INSERT INTO completed_members VALUES(?,?,?)',['part_0000','fixture',json.dumps({'validation':g.pin(path)})])
    folds=[dict(name='v1',fit_cutoff='2026-01-03T00:00Z',start='2026-01-04T00:00Z',end='2026-01-04T01:00Z')]
    config=dict(training_cap=100,max_iter=2,max_leaf_nodes=3,seed=42)
    result=run_validation(g,folds,('lag_1','lead'),config,['utc_day','utc_week','persistence','recent_average','point'])
    assert result['winners']=={'arrivals':'point','departures':'point'}
    before=dict(g.budget['counters']);again=run_validation(g,folds,('lag_1','lead'),config,['utc_day','utc_week','persistence','recent_average','point'])
    assert result==again and g.budget['counters']['model_fits']==before['model_fits']==2
    assert g.budget['counters']['prediction_rows']==before['prediction_rows']==48
    checkpoint=json.loads(Path(result['checkpoints'][0]['path']).read_text())
    Path(checkpoint['predictions']['path']).write_bytes(b'tampered')
    with pytest.raises(ValueError,match='authentication'):
        run_validation(g,folds,('lag_1','lead'),config,['utc_day','utc_week','persistence','recent_average','point'])
