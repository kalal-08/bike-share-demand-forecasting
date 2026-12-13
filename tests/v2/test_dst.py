from datetime import datetime, timezone

import pytest


@pytest.mark.parametrize("start,end,start_status,end_status,start_utc", [
    ("2026-03-08 01:30:00", "2026-03-08 03:30:00", "UNAMBIGUOUS", "UNAMBIGUOUS", "2026-03-08T06:30:00+00:00"),
    ("2025-11-02 01:20:00", "2025-11-02 02:20:00", "AMBIGUOUS_LOCAL_DST", "UNAMBIGUOUS", None),
    ("2026-03-08 02:20:00", "2026-03-08 03:20:00", "NONEXISTENT_LOCAL_TIME", "UNAMBIGUOUS", None),
    ("bad", "2026-04-15 08:10:00", "MISSING_OR_INVALID_TIME", "UNAMBIGUOUS", None),
])
def test_canonical_times_preserve_uncertainty(trip, start, end, start_status, end_status, start_utc):
    from src.v2.data.canonical import canonicalize

    row = canonicalize(dict(trip, started_at=start, ended_at=end), "2026-04", "a" * 64, "part.csv", "b" * 64, 1)
    assert row.started_at_raw == start and row.ended_at_raw == end
    assert row.start_time_status == start_status and row.end_time_status == end_status
    assert (row.started_at_utc.isoformat() if row.started_at_utc else None) == start_utc
    assert row.start_station_version is None and row.production_departure_eligible is None
    assert row.replay_eligible is False
    if start_status == "AMBIGUOUS_LOCAL_DST":
        assert [x.isoformat() for x in row.start_candidates_utc] == [
            "2025-11-02T05:20:00+00:00", "2025-11-02T06:20:00+00:00"]


def test_missing_assignment_does_not_erase_opposite_candidate(trip):
    from src.v2.data.canonical import canonicalize

    row = canonicalize(dict(trip, start_station_id=""), "2026-04", "a" * 64, "p.csv", "b" * 64, 1)
    assert row.start_identity_status == "MISSING_STATION_ID"
    assert row.end_identity_status == "HISTORICAL_VALIDITY_UNVERIFIED"
    assert row.departure_candidate is False and row.arrival_candidate is True
    assert row.production_arrival_eligible is None


def test_bad_coordinates_are_flagged_without_discarding_valid_opposite_endpoint(trip):
    from src.v2.data.canonical import canonicalize

    row = canonicalize(dict(trip, start_lat="nan", end_station_id=""), "2026-04", "a" * 64, "p.csv", "b" * 64, 1)
    assert "BAD_START_COORDINATES" in row.reason_codes
    assert row.departure_candidate and not row.arrival_candidate
    assert row.start_lat is None


def test_duration_is_elapsed_utc_and_cross_month_is_not_truncated(trip):
    from src.v2.data.canonical import canonicalize

    row = canonicalize(dict(trip, started_at="2026-03-08 01:30:00", ended_at="2026-03-08 03:30:00"),
                       "2026-03", "a" * 64, "p.csv", "b" * 64, 1)
    assert row.duration_seconds == 3600
    row = canonicalize(dict(trip, started_at="2026-04-30 23:55:00", ended_at="2026-05-01 00:10:00"),
                       "2026-04", "a" * 64, "p.csv", "b" * 64, 1)
    assert row.source_month == "2026-04"
    assert row.ended_at_utc == datetime(2026, 5, 1, 4, 10, tzinfo=timezone.utc)


def test_invalid_duration_cannot_be_an_endpoint_candidate(trip):
    from src.v2.data.canonical import canonicalize

    row = canonicalize(dict(trip, ended_at=trip["started_at"]), "2026-04", "a" * 64, "p.csv", "b" * 64, 1)
    assert row.row_status == "QUARANTINED" and "INVALID_DURATION" in row.reason_codes
    assert not row.departure_candidate and not row.arrival_candidate


@pytest.mark.parametrize("start,end,seconds", [
    ("2026-03-08 00:00:00", "2026-03-09 00:00:00", 82800),
    ("2025-11-02 00:00:00", "2025-11-03 00:00:00", 90000),
])
def test_local_days_retain_23_or_25_physical_hours(trip, start, end, seconds):
    from src.v2.data.canonical import canonicalize

    row = canonicalize(dict(trip, started_at=start, ended_at=end), "2026-04", "a" * 64, "p.csv", "b" * 64, 1)
    assert row.duration_seconds == seconds
