import json
from datetime import timedelta

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _pin
from src.v2.forecasting.artifacts import publish
from test_forecast_origin import fixture
from test_folds import O
from test_stage3_artifacts import authorization, contract
from test_stage4_consumer import setup_collection


def test_pilot_uses_two_fits_and_reuses_authenticated_checkpoints(tmp_path):
    from src.v2.modeling.pilot import run_pilot, revision
    producer, consumer, grant=setup_collection(tmp_path)
    part=producer/'part_0001'; guard=authorization(part)
    with fixture() as db:
        for table in ('features','leads'):
            cols=['origin_utc']+(['max_feature_bucket_end'] if table=='features' else ['target_start','target_end'])
            db.execute('UPDATE '+table+' SET '+','.join(c+'='+c+"+INTERVAL 1 DAY" for c in cols))
        member=publish(db,part,'accepted',contract(),guard)
    path=producer/'accepted_collection.json'; collection=json.loads(path.read_text()); collection['members']['part_0001']={'output':member}; save_json(path,collection)
    grant.update(collection=_pin(path,lambda:None),members=['part_0000','part_0001'],purpose='STAGE4_GRANT_A',
        execution_revision=revision(),pilot_policy=dict(train_start=O.isoformat(),fit_cutoff=(O+timedelta(days=1)).isoformat(),
            score_start=(O+timedelta(days=1)).isoformat(),score_end=(O+timedelta(days=1,hours=1)).isoformat(),
            features=['lag_1','recent_average','lead'],max_train_per_direction=20,max_iter=2,max_leaf_nodes=3,seed=42))
    grant['limits'].update(model_fits=2,training_rows=40,prediction_rows=96)
    grant.update(expected_source_rows=200,expected_ids=['A','B'])
    save_json(consumer/'authorization.json',grant)
    result=run_pilot(consumer)
    assert result['status']=='PASS_RESOURCE_PILOT_ONLY' and result['prediction_rows']==96
    before=json.loads((consumer/'budget.json').read_text())['counters']
    assert before['model_fits']==2 and before['training_rows']==40 and before['input_rows']==200
    again=run_pilot(consumer)
    after=json.loads((consumer/'budget.json').read_text())['counters']
    assert again['accepted']==result['accepted']
    assert after['model_fits']==2 and after['input_rows']==200
