from datetime import timedelta
import json

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _pin
from src.v2.forecasting.folds import TimeBlock
from src.v2.modeling.consumer import ConsumerGuard
from src.v2.modeling.controller import freeze_decision
from test_forecast_origin import fixture
from test_folds import O
from test_stage4_consumer import setup_collection


def test_holdout_materialization_is_pinned_windowed_and_checkpoint_reusable(tmp_path):
    from src.v2.modeling.materialization import materialize_holdout
    _,consumer,auth=setup_collection(tmp_path)
    source=tmp_path/'stage2';work=source/'accepted';work.mkdir(parents=True)
    with fixture() as db:
        count=db.execute('SELECT count(*) FROM panel').fetchone()[0]
        db.execute('COPY panel TO ? (FORMAT PARQUET)',[str(work/'station_hours.parquet')])
    pin=lambda p:_pin(p,lambda:None)
    save_json(work/'cohort.json',{'cohort_hash':'f'*64,'source_station_ids':['A','B']})
    save_json(work/'ledger.json',{})
    manifest=dict(rows=count,target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',lineage=dict(data_scope='SYNTHETIC_FIXTURE_ONLY',quality_ledger=pin(work/'ledger.json')),outputs={'station_hours.parquet':pin(work/'station_hours.parquet'),'training_cohort.json':pin(work/'cohort.json')})
    save_json(work/'manifest.json',manifest)
    auth.update(stage2_manifest=pin(work/'manifest.json'),cohort='f'*64,stations=['A','B'])
    save_json(consumer/'authorization.json',auth);g=ConsumerGuard(consumer)
    decisions={};decisions['selection']=freeze_decision(g,'selection',{},decisions);decisions['predictor']=freeze_decision(g,'predictor',{},decisions)
    block=TimeBlock('calibration',O,O+timedelta(hours=1))
    ref=materialize_holdout(g,O,O+timedelta(hours=1),block,decisions)
    before=g.budget['counters']['input_rows']
    assert materialize_holdout(g,O,O+timedelta(hours=1),block,decisions)==ref
    assert g.budget['counters']['input_rows']==before==count
