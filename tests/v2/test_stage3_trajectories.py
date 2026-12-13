from datetime import datetime, timedelta, timezone

import pytest

from src.v2.forecasting.baselines import create_leads, trajectory_summary, verify_pilot_population
from src.v2.forecasting.features import FeaturePolicy, create_features
from src.v2.forecasting.folds import EvaluationPlan, RollingFold, TimeBlock
from src.v2.forecasting.origins import create_origins
from test_forecast_origin import fixture
from test_folds import O


def test_partial_predictions_and_missing_labels_are_separate_trajectory_states():
    with fixture(uncertain=(('A','departures',0),('A','arrivals',-1))) as db:
        summary=trajectory_summary(db)
        a=next(r for r in summary if r['source_station_id']=='A' and r['direction']=='departures' and r['baseline']=='utc_week')
        assert (a['prediction_status'],a['evaluation_status'],a['evaluation_leads'])==('COMPLETE','TRAJECTORY_INCOMPLETE',23)
        b=next(r for r in summary if r['source_station_id']=='A' and r['direction']=='arrivals' and r['baseline']=='persistence')
        assert b['prediction_leads']==0
        db.execute("DELETE FROM leads WHERE lead=24 AND source_station_id='B'")
        assert all(r['prediction_status']=='TRAJECTORY_INCOMPLETE' for r in trajectory_summary(db) if r['source_station_id']=='B')


def test_positive_pilot_gate_requires_both_directions_features_and_all_leads():
    with fixture() as db:
        assert verify_pilot_population(db,minimum=1)==2
        db.execute('UPDATE leads SET utc_week=NULL')
        with pytest.raises(ValueError,match='complete common'):
            verify_pilot_population(db,minimum=1)


@pytest.mark.parametrize('start,hours,repeated',[(datetime(2026,3,8,5,tzinfo=timezone.utc),23,False),(datetime(2026,11,1,4,tzinfo=timezone.utc),25,True)])
def test_physical_dst_days_preserve_utc_keys_and_local_offsets(start,hours,repeated):
    with fixture() as db:
        delta=start-O
        db.execute('UPDATE panel SET bucket_start_utc=bucket_start_utc+?,bucket_end_utc=bucket_end_utc+?',[delta,delta])
        if repeated:
            db.execute('UPDATE panel SET research_eligible=false,snapshot_recorded_endpoint_count=NULL WHERE bucket_start_utc IN (?,?)',[start+timedelta(hours=1),start+timedelta(hours=2)])
        create_origins(db,('A',),start,start+timedelta(hours=hours),max_origins=2*hours)
        policy=FeaturePolicy((1,24,168),(24,),24)
        create_features(db,policy)
        blocks=(TimeBlock('train',start-timedelta(days=20),start),TimeBlock('validation',start,start+timedelta(days=2)),TimeBlock('calibration',start+timedelta(days=2),start+timedelta(days=3)),TimeBlock('test',start+timedelta(days=3),start+timedelta(days=4)))
        folds=(RollingFold('dst',start,start,start+timedelta(days=2)),)
        create_leads(db,policy,EvaluationPlan(blocks,folds,start))
        count,unique=db.execute("SELECT count(*),count(DISTINCT target_start) FROM leads WHERE direction='departures' AND lead=1").fetchone()
        assert count==unique==hours
        if repeated:
            assert db.execute("SELECT count(*),count(DISTINCT target_utc_offset_seconds),count(*) FILTER(WHERE label IS NULL) FROM leads WHERE direction='departures' AND lead=1 AND target_local_hour=1").fetchone()==(2,2,2)
        else:
            assert db.execute("SELECT count(*) FROM leads WHERE direction='departures' AND lead=1 AND target_local_hour=2").fetchone()[0]==0
