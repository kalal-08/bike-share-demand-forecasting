import duckdb
import pandas as pd

from src.v2.modeling.consumer import ConsumerGuard
from test_model_contract import rows
from test_stage4_consumer import setup_collection
from scripts.stage0_snapshot import save_json


def test_durable_fit_reuse_does_not_charge_a_second_fit(tmp_path):
    from src.v2.modeling.fitting import fit_checkpoint
    _,consumer,auth=setup_collection(tmp_path)
    auth['limits'].update(model_fits=1,training_rows=100)
    save_json(consumer/'authorization.json',auth)
    with duckdb.connect(str(consumer/'samples.duckdb')) as db:
        db.register('input',rows());db.execute('CREATE TABLE sample_arrivals AS SELECT * FROM input')
    guard=ConsumerGuard(consumer)
    config=dict(max_iter=2,max_leaf_nodes=3,seed=42,training_cap=100)
    first=fit_checkpoint(guard,'sample_arrivals',('lag_1','lead'),pd.Timestamp('2026-01-03T00:00:00Z'),'arrivals',config)
    again=fit_checkpoint(guard,'sample_arrivals',('lag_1','lead'),pd.Timestamp('2026-01-03T00:00:00Z'),'arrivals',config)
    assert first['model']==again['model']
    assert guard.budget['counters']['model_fits']==1 and guard.budget['counters']['training_rows']==24
