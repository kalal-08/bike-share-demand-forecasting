from datetime import timedelta

import duckdb
import pytest

from src.v2.forecasting.folds import TimeBlock
from test_folds import O


def test_holdout_boundary_and_unknown_labels_remain_separate_from_features():
    from src.v2.modeling.holdout import create_evaluation_labels
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        db.execute("CREATE TABLE forecast_keys AS SELECT 'A' source_station_id,'arrivals' direction,?::TIMESTAMPTZ origin_utc, h lead,?::TIMESTAMPTZ+(h-1)*INTERVAL 1 HOUR target_start,?::TIMESTAMPTZ+h*INTERVAL 1 HOUR target_end,7 lag_1 FROM range(1,25) r(h)",[O,O,O])
        db.execute("CREATE TABLE panel AS SELECT 'A' source_station_id,'arrivals' direction,?::TIMESTAMPTZ bucket_start_utc,TRUE research_eligible,5 snapshot_recorded_endpoint_count",[O])
        block=TimeBlock('calibration',O,O+timedelta(hours=1))
        frozen={'selection':'a'*64,'predictor':'b'*64}
        create_evaluation_labels(db,block,frozen)
        assert db.execute('SELECT label,label_status FROM evaluation_labels ORDER BY lead LIMIT 2').fetchall()==[(5,'AVAILABLE'),(None,'WITHHELD_WINDOW')]
        db.execute('UPDATE panel SET research_eligible=FALSE')
        create_evaluation_labels(db,block,frozen)
        assert db.execute('SELECT label,label_status FROM evaluation_labels WHERE lead=1').fetchone()==(None,'TARGET_INELIGIBLE')
        assert db.execute('SELECT DISTINCT lag_1 FROM forecast_keys').fetchall()==[(7,)]


def test_test_labels_require_frozen_calibration_and_final_intent():
    from src.v2.modeling.holdout import create_evaluation_labels
    with duckdb.connect() as db:
        with pytest.raises(ValueError,match='frozen'):
            create_evaluation_labels(db,TimeBlock('test',O,O+timedelta(days=1)),{'selection':'a'*64,'predictor':'b'*64})


def test_holdout_baselines_calendar_and_future_mutation_are_origin_safe():
    from src.v2.modeling.holdout import build_holdout_leads
    from test_forecast_origin import fixture
    block=TimeBlock('calibration',O,O+timedelta(days=1));frozen={'selection':'a'*64,'predictor':'b'*64}
    with fixture() as db:
        build_holdout_leads(db,block,frozen)
        query="SELECT lead,persistence,utc_day,utc_week,target_local_hour,target_local_weekday FROM holdout_leads WHERE source_station_id='A' AND direction='arrivals' ORDER BY lead"
        before=db.execute(query).fetchall()
        assert before[0]==(1,309,286,142,19,7)
        assert before[-1][0]==24 and before[-1][-2:]==(18,1)
        assert db.execute('SELECT count(*) FROM holdout_leads').fetchone()[0]==96
        db.execute('UPDATE panel SET snapshot_recorded_endpoint_count=999999 WHERE bucket_start_utc>=?',[O])
        build_holdout_leads(db,block,frozen)
        assert db.execute(query).fetchall()==before
        assert db.execute('SELECT DISTINCT label FROM holdout_leads').fetchall()==[(999999,)]
