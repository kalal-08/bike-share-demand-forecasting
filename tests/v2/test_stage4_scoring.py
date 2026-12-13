import pandas as pd

from scripts.stage0_snapshot import save_json
from src.v2.forecasting.folds import TimeBlock
from src.v2.modeling.consumer import ConsumerGuard
from src.v2.modeling.controller import freeze_decision
from test_model_contract import rows
from test_stage4_consumer import setup_collection


def test_holdout_scoring_uses_frozen_winners_and_cache_without_new_predictions(tmp_path):
    from src.v2.modeling.scoring import score_holdout
    _,consumer,auth=setup_collection(tmp_path);auth['limits']['prediction_rows']=48
    save_json(consumer/'authorization.json',auth);g=ConsumerGuard(consumer)
    data=rows();other=data.copy();other['direction']='departures';data=pd.concat([data,other],ignore_index=True)
    for name in ('persistence','utc_day','utc_week','recent_average'):data[name]=1.
    path=consumer/'input.parquet';data.to_parquet(path,index=False);ref=g.pin(path)
    decisions={}
    for phase in ('selection','predictor'):decisions[phase]=freeze_decision(g,phase,{},decisions)
    block=TimeBlock('calibration',pd.Timestamp('2026-01-01T00:00Z'),pd.Timestamp('2026-01-02T00:00Z'))
    winners={'arrivals':'utc_day','departures':'utc_week'}
    result=score_holdout(g,ref,block,decisions,winners,{})
    assert score_holdout(g,ref,block,decisions,winners,{})==result
    output=pd.read_parquet(result['path']);assert len(output)==48 and output.point.eq(1).all()
    assert g.budget['counters']['prediction_rows']==48
