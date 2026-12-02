import pandas as pd

from src.v2.forecasting.folds import TimeBlock
from src.v2.modeling.consumer import ConsumerGuard
from src.v2.modeling.controller import freeze_decision
from test_stage4_consumer import setup_collection


def test_all_direction_lead_groups_calibrate_and_reuse_checkpoints(tmp_path):
    from src.v2.modeling.intervals import calibrate_partitions, apply_intervals
    _,consumer,_=setup_collection(tmp_path);g=ConsumerGuard(consumer)
    data=pd.DataFrame([dict(source_station_id='A',direction=d,lead=h,origin_utc=pd.Timestamp('2026-05-01T00:00Z')+pd.Timedelta(hours=i),point=0.,label=float(i)) for d in ['arrivals','departures'] for h in range(1,25) for i in range(4)])
    path=consumer/'calibration.parquet';data.to_parquet(path,index=False);ref=g.pin(path)
    decisions={}
    for phase in ('selection','predictor'):decisions[phase]=freeze_decision(g,phase,{},decisions)
    block=TimeBlock('calibration',pd.Timestamp('2026-05-01T00:00Z'),pd.Timestamp('2026-05-02T00:00Z'))
    policy=dict(min_pairs=4,min_origins=4,min_days=1,min_ids=1)
    result=calibrate_partitions(g,[ref],block,decisions,policy)
    before=dict(g.budget['counters']);assert calibrate_partitions(g,[ref],block,decisions,policy)==result
    assert g.budget['counters']['derived_rows']==before['derived_rows']
    assert result['status']=='AVAILABLE' and len(result['groups'])==48
    output=apply_intervals(data,result)
    assert output.lower.eq(0).all() and output.upper.eq(3).all()
