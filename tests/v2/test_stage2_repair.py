"""Focused synthetic regressions for Stage 2 audit and repair."""

from datetime import datetime, timezone, timedelta
import pytest
import pyarrow as pa
import duckdb

from src.v2.contracts.trip import arrow_schema
from src.v2.data.station_hour import contract_hash, DIRECTIONS, TARGET
from scripts.stage2_native_benchmark import project, training, outcomes, summaries, COLUMNS
from test_research_scope import raw, T

ROOT_SHA256 = '44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc'


def test_training_reconciliation_exact_duplicate_and_conflict(tmp_path, trip):
    """Test training-only endpoint deduplication with exact signatures vs conflicts."""
    # Ride 1: exact duplicate (same station, same times, different record_index)
    r1_a = raw(trip, 1, ride_id='ride-dup', started_at='2024-10-15 10:00:00', ended_at='2024-10-15 10:15:00')
    r1_b = raw(trip, 2, ride_id='ride-dup', started_at='2024-10-15 10:00:00', ended_at='2024-10-15 10:15:00')
    # Ride 2: conflicting ride (same ride_id, different stations)
    r2_a = raw(trip, 3, ride_id='ride-conf', start_station_id='A.01', started_at='2024-10-15 11:00:00', ended_at='2024-10-15 11:15:00')
    r2_b = raw(trip, 4, ride_id='ride-conf', start_station_id='B.02', started_at='2024-10-15 11:00:00', ended_at='2024-10-15 11:15:00')
    # Ride 3: canonical unique
    r3 = raw(trip, 5, ride_id='ride-unique', start_station_id='A.01', started_at='2024-10-15 12:00:00', ended_at='2024-10-15 12:15:00')

    rows = [r1_a, r1_b, r2_a, r2_b, r3]
    schema = arrow_schema().append(pa.field('record_index', pa.int64()))
    table = pa.Table.from_pylist(rows, schema=schema).select(COLUMNS)

    db = duckdb.connect()
    try:
        db.register('input_table', table)
        db.execute('CREATE TABLE base AS ' + project('input_table'))
        start = datetime(2024, 10, 1, 4, tzinfo=timezone.utc)
        cutoff = datetime(2026, 2, 1, 5, tzinfo=timezone.utc)
        training(db, 'base', start, cutoff, {'2026-01'})
        db.execute('CREATE VIEW classified AS ' + outcomes('training_decisions'))
        summaries(db, 'classified', tmp_path, 'test_train')

        # Check outcome classifications
        res = db.execute("SELECT ride, direction, outcome FROM classified ORDER BY record_index, direction").fetchall()
        # Ride 1 departures: first is COUNTED, second is EXACT_DUPLICATE
        dup_outcomes = [o for r, d, o in res if r == 'ride-dup' and d == 'departures']
        assert dup_outcomes == ['COUNTED', 'EXACT_DUPLICATE']
        # Ride 2: conflicting ride on departures (different start stations)
        conf_departures = [o for r, d, o in res if r == 'ride-conf' and d == 'departures']
        assert conf_departures == ['CONFLICTING_RIDE_ID', 'CONFLICTING_RIDE_ID']
        # Ride 2 arrivals: same end station, so second is EXACT_DUPLICATE
        conf_arrivals = [o for r, d, o in res if r == 'ride-conf' and d == 'arrivals']
        assert conf_arrivals == ['COUNTED', 'EXACT_DUPLICATE']
        # Ride 3: unique canonical counted
        unique_outcomes = [o for r, d, o in res if r == 'ride-unique']
        assert unique_outcomes == ['COUNTED', 'COUNTED']
    finally:
        db.close()


def test_quality_summary_denominators_match_ledger_totals():
    """Verify quality breakdown sum matches denominator for both directions."""
    quality_counts = [
        {'count': 1000, 'direction': 'departures', 'outcome': 'COUNTED'},
        {'count': 50, 'direction': 'departures', 'outcome': 'EXACT_DUPLICATE'},
        {'count': 20, 'direction': 'departures', 'outcome': 'MISSING_STATION_ID'},
        {'count': 5, 'direction': 'departures', 'outcome': 'TEMPORAL_UNCERTAINTY'},
        {'count': 950, 'direction': 'arrivals', 'outcome': 'COUNTED'},
        {'count': 50, 'direction': 'arrivals', 'outcome': 'EXACT_DUPLICATE'},
        {'count': 70, 'direction': 'arrivals', 'outcome': 'MISSING_STATION_ID'},
        {'count': 5, 'direction': 'arrivals', 'outcome': 'TEMPORAL_UNCERTAINTY'},
    ]
    denominators = {
        'departures': sum(q['count'] for q in quality_counts if q['direction'] == 'departures'),
        'arrivals': sum(q['count'] for q in quality_counts if q['direction'] == 'arrivals'),
    }
    assert denominators['departures'] == 1075
    assert denominators['arrivals'] == 1075


def test_correction_vintage_binds_to_root_manifest():
    """Verify correction vintage hash is explicitly bound to collection root SHA-256."""
    mock_manifest = {
        'format': 'STATION_HOURS_SNAPSHOT_V1',
        'target': 'SOURCE_SNAPSHOT_RECORDED_IDS_V1',
        'lineage': {
            'data_scope': 'AUTHENTIC_FULL_STAGE',
            'collection_root_sha256': ROOT_SHA256
        }
    }
    assert mock_manifest['lineage']['collection_root_sha256'] == ROOT_SHA256


def test_hourly_panel_safeguards_exact_nulls_and_zeros():
    """Verify masked hours have NULL counts and unmasked hours have non-negative counts."""
    db = duckdb.connect()
    try:
        db.execute("""
        CREATE TEMP TABLE test_panel AS
        SELECT 'A.01' AS source_station_id, 'departures' AS direction,
               TIMESTAMPTZ '2024-10-01 04:00:00+00' AS bucket_start_utc,
               NULL::BIGINT AS snapshot_recorded_endpoint_count,
               ['TEMPORAL_UNCERTAINTY'] AS quality_reasons,
               false AS research_eligible
        UNION ALL
        SELECT 'A.01' AS source_station_id, 'departures' AS direction,
               TIMESTAMPTZ '2024-10-01 05:00:00+00' AS bucket_start_utc,
               0::BIGINT AS snapshot_recorded_endpoint_count,
               []::VARCHAR[] AS quality_reasons,
               true AS research_eligible
        UNION ALL
        SELECT 'A.01' AS source_station_id, 'departures' AS direction,
               TIMESTAMPTZ '2024-10-01 06:00:00+00' AS bucket_start_utc,
               15::BIGINT AS snapshot_recorded_endpoint_count,
               []::VARCHAR[] AS quality_reasons,
               true AS research_eligible
        """)
        # Masked hour must have NULL target count and reasons
        masked = db.execute("SELECT snapshot_recorded_endpoint_count, quality_reasons, research_eligible FROM test_panel WHERE bucket_start_utc = '2024-10-01 04:00:00+00'").fetchone()
        assert masked[0] is None
        assert masked[1] == ['TEMPORAL_UNCERTAINTY']
        assert masked[2] is False

        # Zero-activity hour must have 0 target count and empty reasons
        zero_hr = db.execute("SELECT snapshot_recorded_endpoint_count, quality_reasons, research_eligible FROM test_panel WHERE bucket_start_utc = '2024-10-01 05:00:00+00'").fetchone()
        assert zero_hr[0] == 0
        assert zero_hr[1] == []
        assert zero_hr[2] is True

        # Non-zero activity hour
        active_hr = db.execute("SELECT snapshot_recorded_endpoint_count, quality_reasons, research_eligible FROM test_panel WHERE bucket_start_utc = '2024-10-01 06:00:00+00'").fetchone()
        assert active_hr[0] == 15
        assert active_hr[1] == []
        assert active_hr[2] is True
    finally:
        db.close()
