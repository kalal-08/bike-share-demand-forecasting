import io
from datetime import datetime, timezone

import pytest

from scripts import stage0_audit as audit


def test_transfer_budget_stops_before_writing_excess_bytes(tmp_path):
    target = tmp_path / "part"
    with pytest.raises(audit.LimitExceeded):
        audit.copy_bounded(io.BytesIO(b"abcdef"), target, 5, lambda: None)
    assert target.stat().st_size <= 5


def test_range_request_cannot_start_when_budget_is_exhausted(tmp_path, monkeypatch):
    monkeypatch.setattr(audit, "OUT", tmp_path)
    budget = {"reserved_bytes": 4, "received_bytes": 0, "limit_bytes": 5}
    with pytest.raises(audit.LimitExceeded):
        audit.download_ranges("http://not-contacted.invalid/file", tmp_path / "source.zip", 2,
                              budget, lambda: None)
    assert budget["reserved_bytes"] == 4
    assert not (tmp_path / "source.zip").exists()


def test_row_reservations_survive_a_new_call(tmp_path, monkeypatch):
    import json

    monkeypatch.setattr(audit, "OUT", tmp_path)
    audit.reserve_parse_rows(499999)
    with pytest.raises(audit.LimitExceeded):
        audit.reserve_parse_rows(2)
    assert json.loads((tmp_path / "parse_budget.json").read_text())["reserved_rows"] == 499999


def test_pending_write_cannot_breach_disk_reserve(tmp_path, monkeypatch):
    from collections import namedtuple

    usage = namedtuple("Usage", "total used free")
    monkeypatch.setattr(audit.shutil, "disk_usage", lambda _: usage(20 * audit.GIB, 0, 10 * audit.GIB + 2))
    target = tmp_path / "part"
    with pytest.raises(audit.LimitExceeded):
        audit.copy_bounded(io.BytesIO(b"abc"), target, 100, lambda: None)
    assert target.stat().st_size == 0


def test_wall_clock_watchdog_stops_a_stalled_operation(tmp_path):
    import json
    import subprocess
    import sys

    program = (
        "import sys,time; from pathlib import Path; from scripts import stage0_audit as a; "
        f"a.OUT=Path({str(tmp_path)!r}); a.PRIVATE=a.OUT/'private'; "
        "a.inventory=lambda guard: time.sleep(30); "
        "sys.argv=['stage0_audit','--max-seconds','1']; a.main()"
    )
    result = subprocess.run([sys.executable, "-c", program], cwd=audit.ROOT, timeout=5,
                            capture_output=True, text=True)
    assert result.returncode == 124
    assert json.loads((tmp_path / "deadline_exceeded.json").read_text())["status"] == "BLOCKED"


def test_archive_paths_and_decompression_are_bounded():
    import zipfile

    for name in ["../escape.csv", "/absolute.csv", "C:/escape.csv", "a\\..\\escape.csv"]:
        with pytest.raises(ValueError):
            audit.validate_member(zipfile.ZipInfo(name))
    info = zipfile.ZipInfo("safe.csv")
    info.file_size = 10000
    info.compress_size = 1
    with pytest.raises(ValueError):
        audit.validate_member(info, max_ratio=100)


def test_sampling_does_not_parse_one_record_past_its_budget(tmp_path, monkeypatch):
    import csv
    import zipfile

    monkeypatch.setattr(audit, "PRIVATE", tmp_path / "samples")
    monkeypatch.setattr(audit, "OUT", tmp_path)
    archive = tmp_path / "sample.zip"
    with zipfile.ZipFile(archive, "w") as dest:
        dest.writestr("sample.csv", "ride_id,started_at,ended_at,start_station_id,end_station_id\n"
                      "a,2026-04-01 00:00:00,2026-04-01 00:01:00,A,B\n"
                      "b,2026-04-01 00:02:00,2026-04-01 00:03:00,A,B\n"
                      + "x" * 256 + ",bad,bad,A,B\n")
    previous = csv.field_size_limit(64)
    try:
        _, result = audit.inspect_archive(archive, "2026-04", 2, lambda: None)
        assert result["quality_counts"]["rows_parsed"] == 2
    finally:
        csv.field_size_limit(previous)


def test_dst_ambiguity_is_not_assigned_an_invented_offset():
    assert audit.utc_candidates("2025-11-02 01:30:00") == [
        "2025-11-02T05:30:00+00:00", "2025-11-02T06:30:00+00:00"
    ]
    assert audit.utc_candidates("2026-03-08 02:30:00") == []
    assert audit.local_day_hours("2025-11-02") == 25
    assert audit.local_day_hours("2026-03-08") == 23


def test_quality_loss_never_becomes_complete_zero():
    assert audit.bucket_quality(source_complete=True, unresolved_events=1) == "PARTIAL_SOURCE"
    assert audit.bucket_quality(source_complete=False, unresolved_events=0) == "SOURCE_MISSING"
    assert audit.bucket_quality(source_complete=True, unresolved_events=0) == "COMPLETE"


def test_calibration_insufficient_order_statistic_is_not_capped():
    assert audit.calibration_quantile([1, 2], min_samples=1) is None
    assert audit.calibration_quantile([1, 2, 3, 4], min_samples=1) == 4
    assert audit.calibration_quantile([1, 2, 3, 4], min_samples=100) is None


def test_boundary_crossing_exclusion_uses_strict_origin_comparison():
    origin = datetime(2026, 6, 1, 10, tzinfo=timezone.utc)
    assert audit.crosses_origin("2026-06-01T09:59:00+00:00", "2026-06-01T10:01:00+00:00", origin)
    assert not audit.crosses_origin("2026-06-01T10:00:00+00:00", "2026-06-01T10:01:00+00:00", origin)
