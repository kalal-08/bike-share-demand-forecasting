from datetime import timedelta

from src.v2.forecasting.folds import training_sql
from src.v2.forecasting.origins import create_origins
from src.v2.forecasting.features import create_features, FeaturePolicy
from src.v2.forecasting.baselines import create_leads
from test_forecast_origin import fixture
from test_folds import O, plan


def test_label_maturity_is_separate_from_origin_split():
    with fixture() as db:
        create_origins(db, ('A',), O-timedelta(hours=1), O, max_origins=2)
        policy=FeaturePolicy((1,), (24,), 24)
        create_features(db,policy);create_leads(db,policy,plan())
        assert db.execute("SELECT count(DISTINCT role) FROM leads").fetchone()[0] == 1
        rows=db.execute(training_sql(plan(), 'v1')+' ORDER BY direction,lead').to_arrow_table().to_pylist()
        assert len(rows)==2 and all(row['lead']==1 for row in rows)
        assert db.execute('SELECT count(*) FROM leads').fetchone()[0]==48


def test_calibration_and_final_test_labels_are_withheld():
    with fixture() as db:
        create_origins(db, ('A',), O+timedelta(days=3), O+timedelta(days=3,hours=1),max_origins=2)
        policy=FeaturePolicy((1,), (24,), 24)
        create_features(db,policy);create_leads(db,policy,plan())
        assert db.execute("SELECT count(*) FROM leads WHERE label IS NOT NULL OR label_status!='WITHHELD_ROLE'").fetchone()[0]==0
