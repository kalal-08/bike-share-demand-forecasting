import csv
import hashlib
import io
import json
import sqlite3
import subprocess
import sys
import threading
import time
import zipfile
from datetime import datetime, timezone

import pytest

from scripts.stage0_audit import LimitExceeded


FIELDS = ["ride_id", "started_at", "ended_at", "start_station_id", "end_station_id"]


def ride(ride_id="one", start="5276.04", end="OTHER", at="2026-04-08 00:10:00"):
    return dict(zip(FIELDS, [ride_id, at, at.replace(":10:", ":20:"), start, end]))


def archive_fixture(tmp_path, groups):
    path = tmp_path / "fixture.zip"
    manifest = []
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, rows in enumerate(groups, 1):
            content = io.StringIO(newline="")
            writer = csv.DictWriter(content, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
            raw = content.getvalue().encode()
            name = f"part{index}.csv"
            archive.writestr(name, raw)
            manifest.append(dict(member_path=name, member_sha256=hashlib.sha256(raw).hexdigest(),
                                 header=FIELDS, size_bytes=len(raw)))
    for entry in manifest:
        entry["zip_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    return path, manifest


def test_snapshot_scans_all_members_and_keeps_populations_separate(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path, manifest = archive_fixture(tmp_path, [[ride()], [ride("two", "", "5276.04")]])
    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    reservations = []
    result = snapshot.scan_snapshot(path, manifest, ledger, reservations.append, lambda: None, batch_size=1)
    assert result["source_snapshot_complete"] is True
    assert result["calendar_window_complete"] == "NOT_VERIFIED"
    assert result["parsed_rows"] == 2
    assert len(result["members"]) == 2
    assert ledger.summary()["departures"] == {
        "source_endpoints": 2, "selected_raw_id": 1, "other_raw_id": 0, "unassigned": 1, "quarantined": 0}
    grid = ledger.snapshot_grid(True)
    assert grid["5276.04", "departures", "2026-04-08T04:00:00+00:00"]["count"] == 1
    assert grid["5276.04", "arrivals", "2026-04-08T04:00:00+00:00"]["count"] == 1
    assert grid["5276.04", "departures", "2026-04-08T05:00:00+00:00"]["count"] == 0
    assert all(cell["production_count"] is None for cell in grid.values())
    assert all(cell["scope"] == "SOURCE_SNAPSHOT_ONLY" for cell in grid.values())
    saved = ledger.db.execute("SELECT payload FROM quality WHERE reason='UNASSIGNED'").fetchone()
    endpoint = json.loads(saved[0])
    assert endpoint["member"] == "part2.csv" and endpoint["row_number"] == 1
    assert endpoint["timestamp"]["raw"] == "2026-04-08 00:10:00"
    assert endpoint["station_id_raw"] == ""
    assert sum(reservations) >= result["parsed_rows"]
    ledger.close()


@pytest.mark.parametrize("start,end,departures,arrivals,unassigned", [
    ("5276.04", "5276.04", 1, 1, 0), ("", "5276.04", 0, 1, 1),
    ("5276.04", "", 1, 0, 1), ("", "", 0, 0, 2),
    (123, "5276.04", 0, 1, 1), ("OTHER", "5276.04", 0, 1, 0)])
def test_endpoint_assignment_is_independent_and_not_historical_validation(
        tmp_path, start, end, departures, arrivals, unassigned):
    from scripts import stage0_snapshot as snapshot

    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    ledger.add(ride(start=start, end=end), "synthetic.csv", 1)
    grid = ledger.snapshot_grid(True)
    hour = "2026-04-08T04:00:00+00:00"
    assert grid["5276.04", "departures", hour]["count"] == departures
    assert grid["5276.04", "arrivals", hour]["count"] == arrivals
    assert sum(x["unassigned"] for x in ledger.summary().values()) == unassigned
    assert ledger.summary()["departures"]["other_raw_id"] == int(start == "OTHER")
    assert ledger.snapshot_grid(False)["5276.04", "departures", hour]["count"] is None
    ledger.close()


def test_duplicate_conflict_blocks_snapshot_without_last_write_wins(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path, manifest = archive_fixture(tmp_path, [[ride()], [ride(), ride(end="5276.04")]])
    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    result = snapshot.scan_snapshot(path, manifest, ledger, lambda n: None, lambda: None)
    assert result["parsed_rows"] == 3
    assert result["exact_duplicates"] == 1 and result["conflicting_duplicates"] == 1
    assert result["source_snapshot_complete"] is False
    assert len(result["members"]) == 2
    assert all(cell["count"] is None for cell in ledger.snapshot_grid(False).values())
    assert ledger.db.execute("SELECT count(*) FROM duplicates").fetchone()[0] == 2
    ledger.close()


@pytest.mark.parametrize("failure", ["member_hash", "missing_member", "guard", "reservation"])
def test_incomplete_or_unverified_member_never_produces_complete_counts(tmp_path, failure):
    from scripts import stage0_snapshot as snapshot

    path, manifest = archive_fixture(tmp_path, [[ride()], [ride("two")]])
    if failure == "member_hash":
        manifest[1]["member_sha256"] = "0" * 64
    if failure == "missing_member":
        manifest.pop()
    calls = []

    def reserve(count):
        calls.append(count)
        if failure == "reservation":
            raise LimitExceeded("fixture row ceiling")

    def guard():
        if failure == "guard":
            raise LimitExceeded("fixture runtime ceiling")

    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    result = snapshot.scan_snapshot(path, manifest, ledger, reserve, guard, batch_size=1)
    assert result["source_snapshot_complete"] is False
    assert result["error"]
    if failure == "reservation":
        assert result["parsed_rows"] == 0
    assert all(cell["count"] is None for cell in ledger.snapshot_grid(False).values())
    ledger.close()


def test_timestamp_quarantine_taints_both_fall_hours_and_preserves_spring_skip(tmp_path):
    from scripts import stage0_snapshot as snapshot
    from scripts.stage0_followup import physical_hours

    hours = physical_hours(datetime(2025, 11, 2, 4, tzinfo=timezone.utc),
                           datetime(2025, 11, 3, 5, tzinfo=timezone.utc))
    ledger = snapshot.SnapshotLedger(tmp_path / "fall.sqlite", hours=hours)
    ledger.add(dict(ride(at="2025-11-02 01:10:00"), ended_at="2025-11-02 02:20:00"), "f.csv", 1)
    grid = ledger.snapshot_grid(True)
    assert len(grid) == 50
    for hour in ["2025-11-02T05:00:00+00:00", "2025-11-02T06:00:00+00:00"]:
        assert grid["5276.04", "departures", hour]["count"] is None
    ledger.close()
    hours = physical_hours(datetime(2026, 3, 8, 5, tzinfo=timezone.utc),
                           datetime(2026, 3, 9, 4, tzinfo=timezone.utc))
    ledger = snapshot.SnapshotLedger(tmp_path / "spring.sqlite", hours=hours)
    ledger.add(ride(at="2026-03-08 03:10:00"), "s.csv", 1)
    assert len(ledger.snapshot_grid(True)) == 46
    assert all(cell["count"] is not None for cell in ledger.snapshot_grid(True).values())
    ledger.add(ride("bad", at="2026-03-08 02:10:00"), "s.csv", 2)
    assert all(cell["count"] is None for key, cell in ledger.snapshot_grid(True).items()
               if key[1] == "departures")
    ledger.close()


def test_invalid_duration_and_unbounded_selected_time_are_not_genuine_zeros(tmp_path):
    from scripts import stage0_snapshot as snapshot

    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    ledger.add(dict(ride(), ended_at="2026-04-08 00:00:00"), "f.csv", 1)
    assert ledger.snapshot_grid(True)["5276.04", "departures", "2026-04-08T04:00:00+00:00"]["count"] is None
    ledger.add(ride("two", start="OTHER", end="5276.04", at="bad"), "f.csv", 2)
    assert all(cell["count"] is None for key, cell in ledger.snapshot_grid(True).items() if key[1] == "arrivals")
    ledger.close()


def test_all_24_leads_ignore_future_labels_and_report_rejected_origins(tmp_path):
    from scripts import stage0_snapshot as snapshot

    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    ledger.add(ride(start="5276.04", end="5276.04"), "f.csv", 1)
    grid = ledger.snapshot_grid(True)
    before = snapshot.evaluate_origins(grid)
    assert len(before) == 7 and all(x["eligible"] for x in before)
    assert len(before[0]["predictions"]) == 48
    assert before[0]["predictions"][0]["prediction"] == 1
    assert before[0]["predictions"][0]["label"] == 0
    for key, cell in grid.items():
        if key[2] >= "2026-04-15T04:00:00+00:00":
            cell["count"] = 999
    after = snapshot.evaluate_origins(grid)
    assert [x["prediction"] for x in after[0]["predictions"]] == [x["prediction"] for x in before[0]["predictions"]]
    assert all(x["label"] == 999 for x in after[0]["predictions"])
    grid["5276.04", "arrivals", "2026-04-08T04:00:00+00:00"].update(count=None, state="PARTIAL_SOURCE")
    rejected = snapshot.evaluate_origins(grid)[0]
    assert rejected["eligible"] is False
    assert rejected["rejections"] == [{"direction": "arrivals", "lead": 1, "role": "history",
                                       "hour_utc": "2026-04-08T04:00:00+00:00", "reasons": []}]
    ledger.close()


def test_exception_preserves_general_ceiling_and_never_refunds_failed_reservations(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path = tmp_path / "parse_budget.json"
    path.write_text(json.dumps({"limit": 5, "reserved_rows": 4}))
    budget = snapshot.ExceptionBudget(path, tmp_path / "exception.json", ceiling=8)
    budget.reserve(3)
    with pytest.raises(LimitExceeded):
        budget.reserve(2)
    assert json.loads(path.read_text())["limit"] == 5
    assert json.loads(path.read_text())["reserved_rows"] == 7
    receipt = json.loads((tmp_path / "exception.json").read_text())
    assert receipt["prior_reserved_rows"] == 4
    assert receipt["accounting_authority"] == path.name
    with pytest.raises(FileExistsError):
        snapshot.ExceptionBudget(path, tmp_path / "exception.json", ceiling=8)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows denies atomic replacement while a reader holds the receipt")
def test_receipt_reader_cannot_interrupt_durable_row_reservations(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path, receipt = tmp_path / "parse_budget.json", tmp_path / "exception.json"
    path.write_text(json.dumps({"limit": 5, "reserved_rows": 4}))
    budget = snapshot.ExceptionBudget(path, receipt, ceiling=8)
    with receipt.open("r") as reader:
        assert reader.read()
        budget.reserve(2)
    assert json.loads(path.read_text())["reserved_rows"] == 6


@pytest.mark.skipif(sys.platform != "win32", reason="Exercises actual Windows reader/replace sharing semantics")
@pytest.mark.parametrize("release_seconds", [.05, .15, .35])
def test_budget_waits_for_released_reader_before_decoding(tmp_path, release_seconds):
    from scripts import stage0_snapshot as snapshot

    source, manifest = archive_fixture(tmp_path, [[ride()]])
    path = tmp_path / "parse_budget.json"
    path.write_text(json.dumps({"limit": 5, "reserved_rows": 4}))
    budget = snapshot.ExceptionBudget(path, tmp_path / "receipt.json", ceiling=8)
    reader = path.open("r")
    assert reader.read()
    released = threading.Event()

    def release():
        reader.close()
        released.set()

    timer = threading.Timer(release_seconds, release)
    timer.start()
    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    real_add = ledger.add

    def add_only_after_persisted(row, member, row_number):
        assert released.is_set()
        assert json.loads(path.read_text())["reserved_rows"] == 5
        real_add(row, member, row_number)

    ledger.add = add_only_after_persisted
    try:
        result = snapshot.scan_snapshot(source, manifest, ledger, budget.reserve, lambda: None, batch_size=1)
        assert result["source_snapshot_complete"] is True
        assert result["parsed_rows"] == 1
        assert json.loads(path.read_text())["reserved_rows"] == 6
        assert budget.budget["reserved_rows"] == 6
    finally:
        timer.join()
        reader.close()
        ledger.close()


def test_budget_retries_identical_synced_candidate_without_double_charge(tmp_path, monkeypatch):
    from scripts import stage0_snapshot as snapshot

    path = tmp_path / "budget.json"
    path.write_text(json.dumps({"limit": 10, "reserved_rows": 4}))
    budget = snapshot.ExceptionBudget(path, tmp_path / "receipt.json", ceiling=10)
    original = type(path).replace
    attempted_payloads, syncs = [], []
    real_sync = snapshot.os.fsync

    def synced(fd):
        real_sync(fd)
        syncs.append(fd)

    def temporarily_denied(source, target):
        if target == path:
            attempted_payloads.append(source.read_bytes())
            if len(attempted_payloads) <= 2:
                failure = PermissionError("fixture transient Windows sharing denial")
                failure.winerror = 32
                raise failure
        return original(source, target)

    monkeypatch.setattr(snapshot.os, "fsync", synced)
    monkeypatch.setattr(type(path), "replace", temporarily_denied)
    budget.reserve(3)
    assert json.loads(path.read_text())["reserved_rows"] == 7
    assert budget.budget["reserved_rows"] == 7
    assert len(attempted_payloads) == 3 and len(set(attempted_payloads)) == 1
    assert syncs


def test_budget_permanent_denial_preserves_candidate_and_decodes_nothing(tmp_path, monkeypatch):
    from scripts import stage0_snapshot as snapshot

    source, manifest = archive_fixture(tmp_path, [[ride()]])
    path = tmp_path / "budget.json"
    path.write_text(json.dumps({"limit": 5, "reserved_rows": 4}))
    budget = snapshot.ExceptionBudget(path, tmp_path / "receipt.json", ceiling=8)
    original = type(path).replace

    def denied(pending, target):
        if target == path:
            failure = PermissionError("fixture persistent Windows denial")
            failure.winerror = 5
            raise failure
        return original(pending, target)

    monkeypatch.setattr(type(path), "replace", denied)
    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    started = time.monotonic()
    result = snapshot.scan_snapshot(source, manifest, ledger, budget.reserve, lambda: None, batch_size=1)
    elapsed = time.monotonic() - started
    assert result["source_snapshot_complete"] is False and result["parsed_rows"] == 0
    assert .1 <= elapsed < 3
    assert json.loads(path.read_text())["reserved_rows"] == 4
    pending = path.with_suffix(".json.pending")
    assert json.loads(pending.read_text())["reserved_rows"] == 5
    pending_bytes = pending.read_bytes()
    with pytest.raises(FileExistsError):
        budget.reserve(1)
    assert pending.read_bytes() == pending_bytes
    ledger.close()


def test_budget_detects_stale_writer_without_overwriting_newer_debt(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path = tmp_path / "budget.json"
    path.write_text(json.dumps({"limit": 10, "reserved_rows": 4}))
    first = snapshot.ExceptionBudget(path, tmp_path / "first.json", ceiling=10)
    second = snapshot.ExceptionBudget(path, tmp_path / "second.json", ceiling=10)
    first.reserve(3)
    with pytest.raises(ValueError, match="changed"):
        second.reserve(1)
    assert json.loads(path.read_text())["reserved_rows"] == 7


def test_interrupted_candidate_is_preserved_not_overwritten(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path = tmp_path / "budget.json"
    path.write_text(json.dumps({"limit": 10, "reserved_rows": 4}))
    pending = path.with_suffix(".json.pending")
    pending.write_text('{"reserved_rows": 7, "partial"')
    budget = snapshot.ExceptionBudget(path, tmp_path / "receipt.json", ceiling=10)
    with pytest.raises(FileExistsError):
        budget.reserve(1)
    assert pending.read_text() == '{"reserved_rows": 7, "partial"'
    assert json.loads(path.read_text())["reserved_rows"] == 4


def test_replacement_error_after_commit_is_not_a_second_charge(tmp_path, monkeypatch):
    from scripts import stage0_snapshot as snapshot

    path = tmp_path / "budget.json"
    path.write_text(json.dumps({"limit": 10, "reserved_rows": 4}))
    budget = snapshot.ExceptionBudget(path, tmp_path / "receipt.json", ceiling=10)
    original = type(path).replace

    def committed_but_uncertain(source, target):
        result = original(source, target)
        if target == path:
            failure = PermissionError("fixture uncertain successful replacement")
            failure.winerror = 5
            raise failure
        return result

    monkeypatch.setattr(type(path), "replace", committed_but_uncertain)
    budget.reserve(3)
    assert json.loads(path.read_text())["reserved_rows"] == 7
    assert budget.budget["reserved_rows"] == 7
    assert not path.with_suffix(".json.pending").exists()


def test_sync_failure_cannot_advance_budget_or_decode_rows(tmp_path, monkeypatch):
    from scripts import stage0_snapshot as snapshot

    source, manifest = archive_fixture(tmp_path, [[ride()]])
    path = tmp_path / "budget.json"
    path.write_text(json.dumps({"limit": 5, "reserved_rows": 4}))
    budget = snapshot.ExceptionBudget(path, tmp_path / "receipt.json", ceiling=8)

    def disk_full(fd):
        raise OSError(28, "fixture disk full")

    monkeypatch.setattr(snapshot.os, "fsync", disk_full)
    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    result = snapshot.scan_snapshot(source, manifest, ledger, budget.reserve, lambda: None, batch_size=1)
    assert result["parsed_rows"] == 0 and result["source_snapshot_complete"] is False
    assert result["error"]["type"] == "OSError" and "disk full" in result["error"]["reason"]
    assert json.loads(path.with_suffix(".json.pending").read_text())["reserved_rows"] == 5
    assert json.loads(path.read_text())["reserved_rows"] == 4
    assert budget.budget["reserved_rows"] == 4
    ledger.close()


@pytest.mark.parametrize("value", [None, -1, 1.5, True])
def test_malformed_reservation_state_is_rejected_before_receipt(tmp_path, value):
    from scripts import stage0_snapshot as snapshot

    path, receipt = tmp_path / "budget.json", tmp_path / "receipt.json"
    path.write_text(json.dumps({"limit": 10, "reserved_rows": value}))
    with pytest.raises(ValueError):
        snapshot.ExceptionBudget(path, receipt, ceiling=10)
    assert not receipt.exists()


def test_zero_batch_size_cannot_decode_without_reservation(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path, manifest = archive_fixture(tmp_path, [[ride()]])
    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    result = snapshot.scan_snapshot(path, manifest, ledger, lambda n: None, lambda: None, batch_size=0)
    assert result["parsed_rows"] == 0 and result["source_snapshot_complete"] is False
    assert result["error"]["type"] == "ValueError"
    ledger.close()


def test_watchdog_exits_even_when_failure_evidence_cannot_be_written(tmp_path):
    program = (
        "import time; from pathlib import Path; from scripts import stage0_snapshot as s; "
        "s.save_json=lambda *a, **k: (_ for _ in ()).throw(PermissionError('fixture denied report')); "
        f"g=s.ResourceGuard(Path({str(tmp_path)!r}), max_seconds=.2, min_free=0); "
        "g.start(); time.sleep(5)"
    )
    result = subprocess.run([sys.executable, "-B", "-c", program], timeout=4,
                            capture_output=True, text=True)
    assert result.returncode == 124


def test_watchdog_does_not_wait_for_stalled_emergency_writer(tmp_path):
    program = (
        "import time; from pathlib import Path; from scripts import stage0_snapshot as s; "
        "s.save_json=lambda *a, **k: time.sleep(5); "
        f"g=s.ResourceGuard(Path({str(tmp_path)!r}), max_seconds=.2, min_free=0); "
        "g.start(); time.sleep(5)"
    )
    result = subprocess.run([sys.executable, "-B", "-c", program], timeout=3,
                            capture_output=True, text=True)
    assert result.returncode == 124


def test_resource_watchdog_stops_stalled_work_and_records_incomplete_evidence(tmp_path):
    program = (
        "import time; from pathlib import Path; from scripts.stage0_snapshot import ResourceGuard; "
        f"g=ResourceGuard(Path({str(tmp_path)!r}), max_seconds=.2, min_free=0); "
        "g.start(); time.sleep(5)"
    )
    result = subprocess.run([sys.executable, "-B", "-c", program], timeout=4,
                            capture_output=True, text=True)
    assert result.returncode == 124
    report = json.loads((tmp_path / "resource_stop.json").read_text())
    assert report["source_snapshot_complete"] is False
    assert "runtime" in report["reason"]


@pytest.mark.parametrize("resource", ["rss", "disk", "free"])
def test_resource_guard_rejects_unsafe_work_before_scan(tmp_path, resource):
    from scripts import stage0_snapshot as snapshot

    guard = snapshot.ResourceGuard(tmp_path, min_free=0)
    if resource == "rss":
        guard.max_rss = 1
    elif resource == "disk":
        (tmp_path / "occupied").write_bytes(b"fixture")
        guard.max_disk = 1
    else:
        guard.min_free = 10**20
    with pytest.raises(LimitExceeded):
        guard.check()


def test_resource_guard_stops_before_exhausting_available_machine_ram(tmp_path):
    from scripts import stage0_snapshot as snapshot
    from types import SimpleNamespace

    guard = snapshot.ResourceGuard(tmp_path, min_free=0, min_available_ram=64 * 1024**2)
    guard.available_memory = lambda: SimpleNamespace(available=32 * 1024**2)
    with pytest.raises(LimitExceeded, match="available RAM"):
        guard.check()
    assert guard.measurements()["minimum_available_ram_bytes"] == 32 * 1024**2


def test_malformed_decoded_row_is_charged_and_reported_not_lost(tmp_path):
    from scripts import stage0_snapshot as snapshot

    path, manifest = archive_fixture(tmp_path, [[ride()]])
    with zipfile.ZipFile(path, "a") as archive:
        raw = (",".join(FIELDS) + "\none,2026-04-08 00:10:00\n").encode()
        archive.writestr("broken.csv", raw)
    manifest.append(dict(member_path="broken.csv", header=FIELDS, size_bytes=len(raw),
                         member_sha256=hashlib.sha256(raw).hexdigest()))
    for entry in manifest:
        entry["zip_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    ledger = snapshot.SnapshotLedger(tmp_path / "ledger.sqlite")
    result = snapshot.scan_snapshot(path, manifest, ledger, lambda n: None, lambda: None)
    assert result["parsed_rows"] == 2
    assert result["malformed_rows"] == 1
    assert result["source_snapshot_complete"] is False
    ledger.close()


def test_guard_survives_removed_sqlite_journal_and_counts_public_evidence(tmp_path, monkeypatch):
    from scripts import stage0_snapshot as snapshot

    transient = tmp_path / "ledger.sqlite-journal"
    transient.write_bytes(b"journal")
    public = tmp_path.parent / (tmp_path.name + "-report.json")
    public.write_bytes(b"evidence")
    original = type(transient).stat

    def journal_removed(path, *args, **kwargs):
        if path == transient:
            raise FileNotFoundError("journal removed by SQLite commit")
        return original(path, *args, **kwargs)

    guard = snapshot.ResourceGuard(tmp_path, min_free=0, extra_files=[public])
    monkeypatch.setattr(type(transient), "stat", journal_removed)
    guard.check()
    assert guard.peak_disk == 8


@pytest.mark.parametrize("complete", [False, True])
def test_runner_marks_mutation_proof_unverified_without_positive_origins(tmp_path, monkeypatch, complete):
    from scripts import stage0_snapshot as snapshot

    source, manifest = archive_fixture(tmp_path, [[ride()]])
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    source.replace(raw / "202604-citibike-tripdata.zip")
    output = tmp_path / "artifacts"
    output.mkdir()
    (output / "parse_budget.json").write_text(json.dumps({"limit": 500000, "reserved_rows": 0}))
    if not complete:
        manifest[0]["zip_sha256"] = "0" * 64
    (output / "zip_member_manifest.jsonl").write_text("\n".join(json.dumps(x) for x in manifest))
    monkeypatch.setattr(snapshot, "ROOT", tmp_path)
    monkeypatch.setattr(snapshot, "OUT", output)
    monkeypatch.setattr(snapshot, "PRIVATE", tmp_path / "private")
    real_guard = snapshot.ResourceGuard
    monkeypatch.setattr(snapshot, "ResourceGuard", lambda path, **kwargs: real_guard(path, min_free=0, **kwargs))
    monkeypatch.setattr(sys, "argv", ["stage0_snapshot", "--execute-approved-cached-april"])
    assert snapshot.main() == (0 if complete else 1)
    result = json.loads((output / "snapshot_verification.json").read_text())
    assert result["future_label_mutation_invariant"] is (True if complete else None)
    assert result["future_label_mutation_status"] == ("PASS_POSITIVE_SNAPSHOT_ORIGINS" if complete
                                                     else "NOT_VERIFIED_NO_ELIGIBLE_ORIGIN")
    assert len(result["runner_code_sha256"]) == 64
    receipt = json.loads((output / "snapshot_parse_exception.json").read_text())
    assert receipt["reserved_rows"] == result["cumulative_reserved_rows"]


@pytest.mark.parametrize("attempt", ["retry", "final", "final_retry", "memory_recovery"])
def test_explicit_retry_preserves_failure_and_charges_prior_resources(tmp_path, monkeypatch, attempt):
    from scripts import stage0_snapshot as snapshot

    source, manifest = archive_fixture(tmp_path, [[ride()]])
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    source.replace(raw / "202604-citibike-tripdata.zip")
    output = tmp_path / "artifacts"
    output.mkdir()
    prior_work = tmp_path / "private/prior-failure"
    prior_work.mkdir(parents=True)
    (prior_work / "retained.txt").write_text("preserve")
    old_report = output / "snapshot_verification.json"
    old_receipt = output / "snapshot_parse_exception.json"
    old_report.write_text(json.dumps({"private_evidence": "private/prior-failure",
        "resources": {"runtime_seconds": 70.62, "peak_additional_disk_bytes": 4096}}))
    old_receipt.write_text(json.dumps({"status": "CLOSED_NO_RETRY", "reserved_rows": 1000}))
    previous_paths = [old_report, old_receipt]
    final_execution = attempt != "retry"
    if final_execution:
        retry_report = output / "snapshot_retry_verification.json"
        retry_receipt = output / "snapshot_retry_parse_exception.json"
        retry_report.write_text(json.dumps({"private_evidence": "private/prior-failure",
            "resources": {"runtime_seconds": 100, "peak_additional_disk_bytes": 8192}}))
        retry_receipt.write_text(json.dumps({"status": "CLOSED_NO_RETRY", "reserved_rows": 1000}))
        previous_paths += [retry_report, retry_receipt]
    if attempt in {"final_retry", "memory_recovery"}:
        final_report = output / "snapshot_final_verification.json"
        final_receipt = output / "snapshot_final_parse_exception.json"
        final_report.write_text(json.dumps({"private_evidence": "private/prior-failure",
            "resources": {"runtime_seconds": 200, "accounted_processing_seconds": 201,
                          "peak_additional_disk_bytes": 16384}}))
        final_receipt.write_text(json.dumps({"status": "CLOSED_NO_RETRY", "reserved_rows": 1000}))
        previous_paths += [final_report, final_receipt]
    if attempt == "memory_recovery":
        memory_prior_report = output / "snapshot_final_retry_verification.json"
        memory_prior_receipt = output / "snapshot_final_retry_parse_exception.json"
        memory_prior_report.write_text(json.dumps({"private_evidence": "private/prior-failure",
            "resources": {"runtime_seconds": 28, "accounted_processing_seconds": 30,
                          "peak_additional_disk_bytes": 32768}}))
        memory_prior_receipt.write_text(json.dumps({"status": "CLOSED_NO_RETRY", "reserved_rows": 1000}))
        previous_paths += [memory_prior_report, memory_prior_receipt]
    originals = [p.read_bytes() for p in previous_paths]
    (output / "parse_budget.json").write_text(json.dumps({"limit": 500000, "reserved_rows": 1000}))
    (output / "zip_member_manifest.jsonl").write_text("\n".join(json.dumps(x) for x in manifest))
    monkeypatch.setattr(snapshot, "ROOT", tmp_path)
    monkeypatch.setattr(snapshot, "OUT", output)
    monkeypatch.setattr(snapshot, "PRIVATE", tmp_path / "private")
    real_guard = snapshot.ResourceGuard
    arguments = {}

    def guard(path, **kwargs):
        arguments.update(kwargs)
        # This runner fixture shares pytest's imported packages; resource limits have separate failure tests.
        return real_guard(path, min_free=0, **dict(kwargs, max_rss=2 * 1024**3, min_available_ram=0))

    monkeypatch.setattr(snapshot, "ResourceGuard", guard)
    flag = {"retry": "--execute-approved-cached-april-retry", "final": "--execute-approved-stage0-final",
            "final_retry": "--execute-approved-stage0-final-retry",
            "memory_recovery": "--execute-approved-stage0-memory-recovery"}[attempt]
    monkeypatch.setattr(sys, "argv", ["stage0_snapshot", flag])
    assert snapshot.main() == 0
    prefix = {"retry": "snapshot_retry", "final": "snapshot_final", "final_retry": "snapshot_final_retry",
              "memory_recovery": "snapshot_memory_recovery"}[attempt]
    result = json.loads((output / f"{prefix}_verification.json").read_text())
    receipt = json.loads((output / f"{prefix}_parse_exception.json").read_text())
    assert [p.read_bytes() for p in previous_paths] == originals
    assert (prior_work / "retained.txt").read_text() == "preserve"
    assert result["parsed_rows"] == 1
    assert result["prior_reserved_rows"] == 1000
    assert result["cumulative_reserved_rows"] == 2000
    assert receipt["reserved_rows"] == 2000 and receipt["status"] == "CLOSED_NO_RETRY"
    prior_seconds = {"retry": 70.62, "final": 170.62, "final_retry": 371.62, "memory_recovery": 401.62}[attempt]
    prior_disk = {"retry": 4096, "final": 12288, "final_retry": 28672, "memory_recovery": 61440}[attempt]
    assert arguments["max_seconds"] == pytest.approx((3600 if final_execution else 1800) - prior_seconds)
    assert arguments["max_disk"] <= 2 * 1024**3 - prior_disk
    assert arguments["max_rss"] == (128 * 1024**2 if final_execution else 2 * 1024**3)
    assert arguments["min_available_ram"] == (64 * 1024**2 if final_execution else 0)
    assert result["resources"]["experiment_total_runtime_seconds"] >= prior_seconds
    assert result["resources"]["retained_previous_disk_charge_bytes"] >= prior_disk
    assert receipt["ceiling"] == (8000000 if final_execution else 5000000)
    assert result["general_row_limit_unchanged"] == 500000
    with pytest.raises(FileExistsError):
        snapshot.main()


@pytest.mark.parametrize("failure_boundary", ["check", "start"])
def test_failed_preflight_does_not_activate_or_charge_source_attempt(tmp_path, monkeypatch, failure_boundary):
    from scripts import stage0_snapshot as snapshot

    output = tmp_path / "artifacts"
    output.mkdir()
    budget_path = output / "parse_budget.json"
    budget_path.write_text(json.dumps({"limit": 500000, "reserved_rows": 0}))
    original = budget_path.read_bytes()
    monkeypatch.setattr(snapshot, "ROOT", tmp_path)
    monkeypatch.setattr(snapshot, "OUT", output)
    monkeypatch.setattr(snapshot, "PRIVATE", tmp_path / "private")
    monkeypatch.setattr(sys, "argv", ["stage0_snapshot", "--execute-approved-cached-april"])

    def reject_preflight(self):
        raise LimitExceeded("preflight resource reserve")

    monkeypatch.setattr(snapshot.ResourceGuard, failure_boundary, reject_preflight)
    with pytest.raises(LimitExceeded, match="preflight resource reserve"):
        snapshot.main()
    assert budget_path.read_bytes() == original
    assert not (output / "snapshot_parse_exception.json").exists()
    assert not (output / "snapshot_verification.json").exists()
