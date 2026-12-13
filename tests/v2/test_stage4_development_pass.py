from datetime import timedelta

import duckdb

from src.v2.modeling.consumer import ConsumerGuard
from test_folds import O
from test_stage4_consumer import setup_collection


def test_development_samples_are_durable_and_completed_members_are_not_reread(tmp_path):
    from src.v2.modeling.development import prepare_development
    _,consumer,_=setup_collection(tmp_path);g=ConsumerGuard(consumer)
    specs=[('train_arrivals','arrivals',O+timedelta(days=1)),('train_departures','departures',O+timedelta(days=1))]
    prepare_development(g,specs,('lag_1','lead'),2,O+timedelta(days=1),O+timedelta(days=2))
    before=dict(g.budget['counters'])
    with duckdb.connect(str(consumer/'samples.duckdb')) as db:
        assert db.execute('SELECT count(*) FROM train_arrivals').fetchone()[0]==2
    prepare_development(g,specs,('lag_1','lead'),2,O+timedelta(days=1),O+timedelta(days=2))
    assert g.budget['counters']['input_rows']==before['input_rows']==100
