from datetime import timedelta

import duckdb
import pyarrow as pa
import pytest

from src.v2.forecasting.origins import create_origins, validate_panel
from src.v2.forecasting.features import FeaturePolicy, create_features
from src.v2.forecasting.baselines import create_leads
from test_folds import O, plan


def fixture(*, missing=(), uncertain=(), future=0, policy=None):
    db = duckdb.connect()
    db.execute("SET TimeZone='UTC'")
    rows = []
    for station, base in [('A', 10), ('B', 10000)]:
        for direction, extra in [('departures', 0), ('arrivals', 100)]:
            for offset in range(-200, 120):
                if (station, direction, offset) in missing:
                    continue
                valid = (station, direction, offset) not in uncertain
                value = base+extra+offset+200 if offset < 0 else base+extra+200+offset+future
                rows.append(dict(source_station_id=station, direction=direction,
                    bucket_start_utc=O+timedelta(hours=offset),
                    bucket_end_utc=O+timedelta(hours=offset+1), research_eligible=valid,
                    snapshot_recorded_endpoint_count=value if valid else None,
                    quality_reasons=[] if valid else ['AMBIGUOUS_TIMESTAMP'],
                    diagnostic_known_count=999999, completed_trip_count=None,
                    target_definition_version='SOURCE_SNAPSHOT_RECORDED_IDS_V1'))
    # Native storage matches the production Parquet path and avoids optional
    # Python timezone conversion during repeated Arrow scans in this environment.
    db.register('fixture_panel', pa.Table.from_pylist(rows))
    db.execute('CREATE TEMP TABLE panel AS SELECT * FROM fixture_panel')
    db.unregister('fixture_panel')
    validate_panel(db)
    create_origins(db, ('A', 'B'), O, O+timedelta(hours=1), max_origins=4)
    policy = policy or FeaturePolicy((1, 24, 168), (24, 168), 24)
    create_features(db, policy)
    create_leads(db, policy, plan())
    return db


def test_horizon_mapping_features_and_future_mutation_are_exact():
    with fixture() as db, fixture(future=999999) as changed:
        assert db.execute('SELECT count(*) FROM leads').fetchone()[0] == 96
        assert db.execute("SELECT DISTINCT target_definition_version,source_availability_basis FROM leads").fetchall()==[('SOURCE_SNAPSHOT_RECORDED_IDS_V1','RETROSPECTIVE_HISTORICAL_OBSERVATIONS')]
        rows = [tuple(r.values()) for r in db.execute("SELECT lead, target_start, target_end FROM leads WHERE source_station_id='A' AND direction='departures' AND lead IN(1,24) ORDER BY lead").to_arrow_table().to_pylist()]
        assert rows == [(1, O, O+timedelta(hours=1)), (24, O+timedelta(hours=23), O+timedelta(hours=24))]
        assert db.execute("SELECT lag_1,lag_24,lag_168,rolling_mean_24,epoch(max_feature_bucket_end) FROM features WHERE source_station_id='A' AND direction='departures'").fetchone() == (209, 186, 42, 197.5, O.timestamp())
        assert db.execute('SELECT * FROM features ORDER BY ALL').to_arrow_table().equals(changed.execute('SELECT * FROM features ORDER BY ALL').to_arrow_table())
        assert db.execute('SELECT source_station_id,direction,lead,persistence,utc_day,utc_week,recent_average FROM leads ORDER BY ALL').fetchall() == changed.execute('SELECT source_station_id,direction,lead,persistence,utc_day,utc_week,recent_average FROM leads ORDER BY ALL').fetchall()
        assert db.execute('SELECT sum(label) FROM leads').fetchone() != changed.execute('SELECT sum(label) FROM leads').fetchone()


def test_missing_or_masked_history_never_falls_back_to_diagnostics():
    with fixture(missing=(('A','departures',-2),)) as db:
        assert db.execute("SELECT feature_eligible,rolling_mean_24 FROM features WHERE source_station_id='A' AND direction='departures'").fetchone() == (False,None)
        assert db.execute("SELECT count(*) FROM leads WHERE source_station_id='A' AND direction='departures' AND utc_week IS NOT NULL").fetchone()[0] == 24
        assert db.execute("SELECT bool_and(feature_eligible) FROM features WHERE source_station_id='B'").fetchone()[0]
    with fixture(uncertain=(('A','arrivals',-1),('A','departures',0))) as db:
        assert db.execute("SELECT persistence,utc_day,label,label_status FROM leads WHERE source_station_id='A' AND direction='departures' AND lead=1").fetchone() == (209,186,None,'TARGET_INELIGIBLE')
        assert db.execute("SELECT persistence FROM leads WHERE source_station_id='A' AND direction='arrivals' AND lead=1").fetchone()[0] is None
        assert db.execute("SELECT target_quality_reasons FROM leads WHERE source_station_id='A' AND direction='departures' AND lead=1").fetchone()[0]==['AMBIGUOUS_TIMESTAMP']
        assert db.execute("SELECT rolling_masked_hours_24,lag_1_source_reasons FROM features WHERE source_station_id='A' AND direction='arrivals'").fetchone()==(1,['AMBIGUOUS_TIMESTAMP'])


def test_sparse_week_history_is_independent_of_full_feature_history():
    with fixture(missing=(('A','departures',-100),)) as db:
        assert db.execute("SELECT feature_eligible FROM features WHERE source_station_id='A' AND direction='departures'").fetchone()[0] is False
        assert db.execute("SELECT count(*) FROM leads WHERE source_station_id='A' AND direction='departures' AND utc_week IS NOT NULL").fetchone()[0] == 24


def test_origin_budget_uniqueness_and_panel_trust_boundary():
    with fixture() as db:
        with pytest.raises(ValueError, match='budget'):
            create_origins(db, ('A','B'), O, O+timedelta(hours=1), max_origins=3)
        with pytest.raises(ValueError, match='duplicate'):
            create_origins(db, ('A','A'), O, O+timedelta(hours=1), max_origins=4)
        db.execute('CREATE TEMP TABLE invalid AS SELECT * FROM panel UNION ALL SELECT * FROM panel')
        db.execute('CREATE OR REPLACE TEMP TABLE panel AS SELECT * FROM invalid')
        with pytest.raises(ValueError, match='panel'):
            validate_panel(db)
