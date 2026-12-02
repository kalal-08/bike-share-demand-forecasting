from datetime import timedelta

from test_forecast_origin import fixture
from test_folds import O
from src.v2.forecasting.baselines import create_leads
from src.v2.forecasting.features import FeaturePolicy
from src.v2.forecasting.folds import EvaluationPlan,RollingFold,TimeBlock


def test_validation_boundary_preserves_origins_and_withholds_crossing_targets():
    end=O+timedelta(hours=12)
    blocks=(TimeBlock('train',O-timedelta(days=20),O),TimeBlock('validation',O,end),
        TimeBlock('calibration',end,end+timedelta(days=1)),TimeBlock('test',end+timedelta(days=1),end+timedelta(days=2)))
    plan=EvaluationPlan(blocks,(RollingFold('edge',O,O,end),),O)
    with fixture() as db:
        create_leads(db,FeaturePolicy((1,24,168),(24,168),24),plan)
        assert db.execute('SELECT count(*) FROM leads').fetchone()[0]==96
        assert db.execute("SELECT count(*) FROM leads WHERE lead=12 AND label_status='AVAILABLE'").fetchone()[0]==4
        assert db.execute("SELECT count(*) FROM leads WHERE lead>12 AND label_status='WITHHELD_WINDOW' AND label IS NULL").fetchone()[0]==48
