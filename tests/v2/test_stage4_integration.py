import json

import joblib
import pandas as pd
from sklearn.dummy import DummyRegressor

from scripts.stage0_snapshot import save_json
from src.v2.modeling.artifacts import publish_bundle, read_bundle
from src.v2.modeling.calibration import fit_interval, apply_interval
from src.v2.modeling.consumer import ConsumerGuard
from src.v2.modeling.evaluate import matched_metrics
from src.v2.modeling.models import KEYS, fit_model, predict_trajectory
from test_model_contract import rows
from test_stage4_consumer import setup_collection


def test_synthetic_fit_calibrate_evaluate_publish_and_replay(tmp_path):
    _, consumer, _=setup_collection(tmp_path)
    train=rows(); cutoff=pd.Timestamp('2026-01-03T00:00:00Z')
    model=fit_model(train,DummyRegressor(),('lag_1',),cutoff,'arrivals',max_rows=100)
    calibration=fit_interval([2,3,4,5],[2,2,2,2])
    test=rows()
    for column in ('origin_utc','target_start','target_end','max_feature_bucket_end'):
        test[column]+=pd.Timedelta(days=4)
    test['label']=100
    prediction=predict_trajectory(model,test)
    assert prediction.point.eq(2).all()
    assert apply_interval(2,calibration)==(0.,5.)
    # The shifted test distribution misses its intervals; no recalibration is performed.
    assert calibration['radius']==3
    comparison=prediction.merge(test[KEYS+['label']],on=KEYS,validate='one_to_one')
    comparison['baseline']=0.
    metrics=matched_metrics(comparison,('point','baseline'))
    assert all(r['n']==1 for r in metrics)
    assert next(r for r in metrics if r['predictor']=='point')['mae']==98
    work=consumer/'v1';work.mkdir()
    joblib.dump(model,work/'model.joblib')
    save_json(work/'calibration.json',calibration)
    save_json(work/'metrics.json',metrics)
    guard=ConsumerGuard(consumer)
    ref=publish_bundle(guard,'v1',{name:work/name for name in ('model.joblib','calibration.json','metrics.json')},
        {'scope':'SYNTHETIC_FIXTURE_ONLY','fit_cutoff':cutoff.isoformat(),'target':'SOURCE_SNAPSHOT_RECORDED_IDS_V1'})
    accepted=read_bundle(guard,ref)
    # Deserialize only this locally produced model after authenticating its accepted pin.
    loaded=joblib.load(accepted['outputs']['model.joblib']['path'])
    pd.testing.assert_frame_equal(prediction,predict_trajectory(loaded,test))
    assert json.loads((work/'metrics.json').read_text())==metrics
