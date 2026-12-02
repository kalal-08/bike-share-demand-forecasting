"""Opt-in ADR-0008 snapshot diagnostic; never admits production station identities."""

import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import sqlite3
import threading
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scripts.stage0_audit import GIB, OUT, PRIVATE, ROOT, LimitExceeded, digest, validate_member
from scripts.stage0_followup import POLICY_BASIS, TIMESTAMP_POLICY, physical_hours, seasonal_prediction, timestamp_endpoint


STATION = "5276.04"
SCOPE = "SOURCE_SNAPSHOT_ONLY"
DIRECTIONS = ("departures", "arrivals")
START = datetime(2026, 4, 8, 4, tzinfo=timezone.utc)
HOURS = physical_hours(START, START + timedelta(hours=336))
ORIGINS = [datetime(2026, 4, day, 4, tzinfo=timezone.utc) for day in range(15, 22)]


def save_json(path, value, *, expected=None):
    """Sync one candidate and bound Windows sharing retries without replacing pending evidence."""
    temporary = path.with_suffix(path.suffix + ".pending")
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    with temporary.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    # The exclusive pending file serializes cooperating writers. Check after acquiring
    # it so a stale in-memory counter cannot overwrite another writer's newer debt.
    if expected is not None and json.loads(path.read_text()) != expected:
        raise ValueError("authoritative budget changed; reconcile before further decoding")
    deadline, delay = time.monotonic() + 2, .05
    while True:
        try:
            temporary.replace(path)
            return
        except PermissionError as exc:
            if getattr(exc, "winerror", None) not in (5, 32, 33):
                raise
            # An uncertain replacement must not cause a second reservation charge.
            if not temporary.exists() and path.read_text(encoding="utf-8") == payload:
                return
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise
            time.sleep(min(delay, remaining))
            delay = min(.2, delay * 2)


class ExceptionBudget:
    """Charge before decoding; the general ceiling stays unchanged and debt is never refunded."""

    def __init__(self, path, receipt, ceiling=5_000_000):
        self.path, self.receipt, self.ceiling = path, receipt, ceiling
        self.budget = json.loads(path.read_text())
        if (not isinstance(self.budget, dict)
                or any(type(self.budget.get(key)) is not int for key in ("limit", "reserved_rows"))
                or self.budget["limit"] <= 0 or self.budget["reserved_rows"] < 0
                or type(ceiling) is not int or ceiling <= 0):
            raise ValueError("budget limits and reservations must be valid integer counts")
        if self.budget["reserved_rows"] > ceiling:
            raise LimitExceeded("existing reservations exceed check-specific ceiling")
        self.initial = self.budget["reserved_rows"]
        with receipt.open("x", encoding="utf-8") as stream:
            json.dump({"scope": "ADR-0008 single cached-April experiment", "ceiling": ceiling,
                       "prior_reserved_rows": self.initial, "reserved_rows": self.initial,
                       "accounting_authority": path.name,
                       "status": "ACTIVE_ONE_ATTEMPT_NO_RETRY"}, stream, indent=2)

    def reserve(self, count):
        if type(count) is not int or count <= 0:
            raise ValueError("reservation must contain a positive integer row count")
        if self.budget["reserved_rows"] + count > self.ceiling:
            raise LimitExceeded("check-specific cumulative parsed-row ceiling")
        candidate = dict(self.budget, reserved_rows=self.budget["reserved_rows"] + count)
        candidate["check_specific_exception"] = {
            "receipt": self.receipt.name, "ceiling": self.ceiling,
            "scope": "ADR-0008 cached April only; general limit unchanged; no automatic retry"}
        save_json(self.path, candidate, expected=self.budget)
        self.budget = candidate
        # The budget is authoritative. Replacing a second live receipt lets a Windows
        # reader interrupt an already durable reservation; update it only at closure.


class ResourceGuard:
    """Watch stalled work as well as row boundaries; no processing children escape the RSS sum."""

    def __init__(self, path, max_seconds=1800, max_rss=2 * GIB, max_disk=2 * GIB, min_free=10 * GIB,
                 extra_files=(), min_available_ram=0):
        import psutil  # Already available in both existing environments; no installation.

        self.path = path
        self.extra_files = tuple(extra_files)
        self.process = psutil.Process()
        self.available_memory = psutil.virtual_memory
        self.min_available_ram = min_available_ram
        self.lowest_available_ram = self.available_memory().available
        self.max_seconds, self.max_rss, self.max_disk, self.min_free = max_seconds, max_rss, max_disk, min_free
        self.started = time.monotonic()
        self.peak_rss = self.peak_disk = 0
        self.lowest_free = shutil.disk_usage(path).free
        self.stopped = threading.Event()

    def check(self):
        processes = [self.process] + self.process.children(recursive=True)
        rss = 0
        for process in processes:
            info = process.memory_info()
            rss += max(info.rss, getattr(info, "peak_wset", info.rss))
        disk = 0
        for path in list(self.path.rglob("*")) + list(self.extra_files):
            try:
                if path.is_file():
                    disk += path.stat().st_size
            except FileNotFoundError:
                # SQLite removes its rollback journal at commit; this is not a guard failure.
                continue
        free = shutil.disk_usage(self.path).free
        available_ram = self.available_memory().available
        self.peak_rss = max(self.peak_rss, rss)
        self.peak_disk = max(self.peak_disk, disk)
        self.lowest_free = min(self.lowest_free, free)
        self.lowest_available_ram = min(self.lowest_available_ram, available_ram)
        # Reserve write/allocation headroom; stop before the approved hard bounds.
        margin = 16 * 1024**2
        if time.monotonic() - self.started >= self.max_seconds:
            raise LimitExceeded("runtime ceiling")
        if rss >= self.max_rss - margin:
            raise LimitExceeded("RSS ceiling including processing children")
        if disk >= self.max_disk - margin:
            raise LimitExceeded("additional scratch/output disk ceiling")
        if free < self.min_free + margin:
            raise LimitExceeded("free disk reserve")
        if available_ram < self.min_available_ram:
            raise LimitExceeded("available RAM reserve")

    def start(self):
        self.check()

        def watch():
            while not self.stopped.wait(.1):
                try:
                    self.check()
                except LimitExceeded as exc:
                    report = dict(self.measurements(), reason=str(exc),
                                  source_snapshot_complete=False, status="BLOCKED")

                    def record_stop():
                        try:
                            save_json(self.path / "resource_stop.json", report)
                        except OSError:
                            pass  # Emergency evidence is best effort; termination must not wait for disk I/O.

                    writer = threading.Thread(target=record_stop, daemon=True)
                    writer.start()
                    writer.join(timeout=.05)
                    os._exit(124)

        self.thread = threading.Thread(target=watch, daemon=True)
        self.thread.start()

    def measurements(self):
        return {"runtime_seconds": time.monotonic() - self.started, "peak_rss_bytes": self.peak_rss,
                "peak_additional_disk_bytes": self.peak_disk, "minimum_free_disk_bytes": self.lowest_free,
                "minimum_available_ram_bytes": self.lowest_available_ram,
                "rss_includes_processing_children": True}

    def stop(self):
        self.stopped.set()
        if hasattr(self, "thread"):
            self.thread.join(timeout=1)


class SnapshotLedger:
    """Keep raw-ID diagnostics and private quality provenance separate from production validity."""

    def __init__(self, path, station=STATION, hours=HOURS):
        if path.exists():
            raise FileExistsError("a diagnostic scratch database must be new")
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA cache_size=-32768")
        self.db.execute("PRAGMA temp_store=FILE")
        # A rollback journal cannot exceed this bounded main database plus small overhead.
        self.db.execute(f"PRAGMA max_page_count={(2 * GIB - 64 * 1024**2) // (2 * 4096)}")
        self.db.executescript("""
            CREATE TABLE rides(ride TEXT PRIMARY KEY, fingerprint BLOB, member TEXT, row_number INTEGER) WITHOUT ROWID;
            CREATE TABLE quality(reason TEXT, payload TEXT);
            CREATE TABLE duplicates(kind TEXT, payload TEXT);
            CREATE TABLE time_quality(direction TEXT, hour TEXT, rideable_type TEXT, category TEXT, n INTEGER,
                PRIMARY KEY(direction,hour,rideable_type,category)) WITHOUT ROWID;
        """)
        self.station = station
        self.hours = {h.isoformat() for h in hours}
        self.counts, self.categories, self.time_groups = Counter(), Counter(), Counter()
        self.incomplete = defaultdict(set)
        self.rows = self.unique = self.exact = self.conflicts = self.missing_ride_ids = self.malformed = 0
        self.manifest_id = "SYNTHETIC_ONLY"

    def add(self, row, member, row_number):
        self.rows += 1
        provenance = {"manifest_id": self.manifest_id, "member": member, "row_number": row_number}
        ride_id = row.get("ride_id")
        fingerprint = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).digest()
        if not isinstance(ride_id, str) or not ride_id.strip():
            self.missing_ride_ids += 1
            self.db.execute("INSERT INTO quality VALUES (?,?)", ("MISSING_RIDE_ID", json.dumps(dict(provenance, raw=row))))
            return
        inserted = self.db.execute("INSERT OR IGNORE INTO rides VALUES (?,?,?,?)",
                                   (ride_id, fingerprint, member, row_number)).rowcount
        if not inserted:
            previous = self.db.execute("SELECT fingerprint,member,row_number FROM rides WHERE ride=?", (ride_id,)).fetchone()
            exact = previous[0] == fingerprint
            self.exact += int(exact)
            self.conflicts += int(not exact)
            self.db.execute("INSERT INTO duplicates VALUES (?,?)", ("EXACT" if exact else "CONFLICTING",
                json.dumps(dict(provenance, ride_id=ride_id, raw=row,
                                first_member=previous[1], first_row_number=previous[2]))))
            return
        self.unique += 1
        endpoints = [timestamp_endpoint(row.get(field, ""), TIMESTAMP_POLICY) for field in ("started_at", "ended_at")]
        invalid_duration = bool(endpoints[0]["utc"] and endpoints[1]["utc"]
                                and endpoints[1]["utc"] <= endpoints[0]["utc"])
        for side, direction, endpoint in zip(("start", "end"), DIRECTIONS, endpoints):
            station = row.get(f"{side}_station_id")
            assigned = isinstance(station, str) and bool(station.strip())
            uncertain = endpoint["utc"] is None or invalid_duration
            category = ("unassigned" if not assigned else "quarantined" if uncertain
                        else "selected_raw_id" if station == self.station else "other_raw_id")
            self.categories[direction, category] += 1
            buckets = [datetime.fromisoformat(t).replace(minute=0, second=0, microsecond=0).isoformat()
                       for t in endpoint["candidates_utc"]]
            hour = buckets[0] if endpoint["utc"] else "UNKNOWN_TIME"
            self.time_groups[direction, hour, row.get("rideable_type") or "UNKNOWN_TYPE", category] += 1
            if len(self.time_groups) >= 10_000:
                self.flush_groups()
            if not assigned or uncertain or station == self.station:
                payload = dict(provenance, direction=direction, ride_id_raw=ride_id, station_id_raw=station,
                    assignment_status="RAW_ID_ONLY" if assigned else "MISSING_OR_UNUSABLE_ID",
                    timestamp=endpoint, invalid_duration=invalid_duration, candidate_buckets_utc=buckets,
                    historical_identity_validity="NOT_VERIFIED", replay_eligible=False)
                self.db.execute("INSERT INTO quality VALUES (?,?)", (
                    "UNASSIGNED" if not assigned else "QUARANTINED" if uncertain else "SELECTED_RAW_ID", json.dumps(payload)))
            if station != self.station:
                continue
            if uncertain:
                reason = "INVALID_DURATION" if invalid_duration else endpoint["status"]
                for bucket in set(buckets) & self.hours if buckets else self.hours:
                    self.incomplete[direction, bucket].add(reason)
            elif hour in self.hours:
                self.counts[direction, hour] += 1

    def flush_groups(self):
        self.db.executemany("INSERT INTO time_quality VALUES (?,?,?,?,?) ON CONFLICT DO UPDATE SET n=n+excluded.n",
                            [(*key, count) for key, count in self.time_groups.items()])
        self.time_groups.clear()

    def summary(self):
        return {direction: dict(source_endpoints=sum(self.categories[direction, c] for c in
                    ("selected_raw_id", "other_raw_id", "unassigned", "quarantined")),
                    **{c: self.categories[direction, c] for c in
                       ("selected_raw_id", "other_raw_id", "unassigned", "quarantined")}) for direction in DIRECTIONS}

    def snapshot_grid(self, complete):
        result = {}
        for direction in DIRECTIONS:
            for hour in sorted(self.hours):
                reasons = sorted(self.incomplete[direction, hour])
                state = "COMPLETE" if complete and not reasons else "PARTIAL_SOURCE"
                result[self.station, direction, hour] = {"count": self.counts[direction, hour] if state == "COMPLETE" else None,
                    "production_count": None, "state": state, "scope": SCOPE, "reasons": reasons,
                    "historical_identity_validity": "NOT_VERIFIED", "station_service_state": "NOT_VERIFIED"}
        return result

    def close(self):
        self.flush_groups()
        self.db.commit()
        self.db.close()


class HashingReader(io.RawIOBase):
    def __init__(self, source):
        self.source, self.sha, self.bytes = source, hashlib.sha256(), 0

    def readable(self):
        return True

    def readinto(self, buffer):
        data = self.source.read(len(buffer))
        self.sha.update(data)
        self.bytes += len(data)
        buffer[:len(data)] = data
        return len(data)


def scan_snapshot(path, manifest, ledger, reserve, guard, batch_size=1000):
    """Scan every pinned member, charging before parsing; any interrupted path stays incomplete."""
    result = {"scope": SCOPE, "source_snapshot_complete": False, "calendar_window_complete": "NOT_VERIFIED",
              "members": [], "error": None}
    try:
        if type(batch_size) is not int or batch_size <= 0:
            raise ValueError("parsed-row batch size must be a positive integer")
        guard()
        expected_hashes = {entry["zip_sha256"] for entry in manifest}
        archive_hash = digest(path, guard)
        if expected_hashes != {archive_hash}:
            raise ValueError("pinned archive SHA-256 mismatch")
        ledger.manifest_id = archive_hash
        result["zip_sha256"] = archive_hash
        result["compressed_bytes_hashed"] = path.stat().st_size
        with zipfile.ZipFile(path) as archive:
            names = [entry.filename for entry in archive.infolist() if not entry.is_dir()]
            expected = {entry["member_path"]: entry for entry in manifest}
            if len(expected) != len(manifest) or len(set(names)) != len(names) or set(names) != set(expected):
                raise ValueError("expected archive member set differs")
            for name in names:
                info = archive.getinfo(name)
                validate_member(info)
                entry = expected[name]
                if info.file_size != entry["size_bytes"]:
                    raise ValueError("member size differs from manifest")
                count, allowance = 0, 0
                with archive.open(name) as source:
                    hashed = HashingReader(source)
                    with io.TextIOWrapper(io.BufferedReader(hashed), encoding="utf-8-sig", newline="") as text:
                        reader = csv.DictReader(text, strict=True)
                        if reader.fieldnames != entry["header"] or len(set(reader.fieldnames)) != len(reader.fieldnames):
                            raise ValueError("CSV header differs from pinned schema")
                        while True:
                            if count % 1000 == 0:
                                guard()
                                ledger.db.commit()
                            if allowance == 0:
                                reserve(batch_size)
                                allowance = batch_size
                            try:
                                row = next(reader)
                            except StopIteration:
                                break
                            allowance -= 1
                            count += 1
                            if None in row or any(value is None for value in row.values()):
                                ledger.rows += 1
                                ledger.malformed += 1
                                ledger.db.execute("INSERT INTO quality VALUES (?,?)", ("MALFORMED_CSV",
                                    json.dumps({"manifest_id": archive_hash, "member": name, "row_number": count, "raw": row})))
                                raise ValueError("malformed CSV record; snapshot eligibility unresolved")
                            ledger.add(row, name, count)
                            if ledger.rows % 100_000 == 0:
                                print(json.dumps({"parsed_rows": ledger.rows, "scope": SCOPE,
                                                  "source_snapshot_complete": False}), flush=True)
                if hashed.sha.hexdigest() != entry["member_sha256"] or hashed.bytes != entry["size_bytes"]:
                    raise ValueError("member SHA-256 or byte count differs")
                result["members"].append({"member": name, "parsed_rows": count, "bytes": hashed.bytes,
                    "sha256": hashed.sha.hexdigest(), "crc_status": "PASS", "eof": True})
                print(json.dumps({"member_complete": name, "parsed_rows": ledger.rows}), flush=True)
        ledger.flush_groups()
        ledger.db.commit()
        if ledger.conflicts or ledger.missing_ride_ids:
            raise ValueError("unreconciled conflicting or missing ride IDs")
        if (ledger.rows != ledger.unique + ledger.exact + ledger.conflicts + ledger.missing_ride_ids + ledger.malformed
                or ledger.db.execute("SELECT count(*) FROM rides").fetchone()[0] != ledger.unique
                or any(group["source_endpoints"] != ledger.unique for group in ledger.summary().values())):
            raise ValueError("row/endpoint reconciliation failed")
        guard()
        result["source_snapshot_complete"] = True
    except (LimitExceeded, ValueError, OSError, csv.Error, zipfile.BadZipFile, sqlite3.Error) as exc:
        result["error"] = {"type": type(exc).__name__, "reason": str(exc)}
    result.update(parsed_rows=ledger.rows, unique_rows=ledger.unique, exact_duplicates=ledger.exact,
                  conflicting_duplicates=ledger.conflicts, missing_ride_ids=ledger.missing_ride_ids,
                  malformed_rows=ledger.malformed, endpoint_categories=ledger.summary(),
                  accounting_basis="Raw rows reconcile to unique + exact duplicates + conflicting duplicates + missing ride IDs + malformed rows; endpoint categories use unique rows")
    return result


def evaluate_origins(grid, origins=ORIGINS):
    """Only required weekly-lag and target cells govern snapshot baseline eligibility."""
    results = []
    for origin in origins:
        rejected, predictions = [], []
        for direction in DIRECTIONS:
            for lead in range(1, 25):
                target = origin + timedelta(hours=lead - 1)
                for role, hour in (("history", target - timedelta(hours=168)), ("target", target)):
                    cell = grid.get((STATION, direction, hour.isoformat()), {})
                    if cell.get("state") != "COMPLETE" or cell.get("count") is None:
                        rejected.append({"direction": direction, "lead": lead, "role": role,
                            "hour_utc": hour.isoformat(), "reasons": cell.get("reasons", [])})
                predictions.append({"direction": direction, "lead": lead,
                    "prediction": seasonal_prediction(grid, STATION, direction, origin, lead),
                    "label": grid.get((STATION, direction, target.isoformat()), {}).get("count")})
        results.append({"origin_utc": origin.isoformat(), "scope": SCOPE, "eligible": not rejected,
                        "rejections": rejected, "predictions": predictions})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    execution = parser.add_mutually_exclusive_group(required=True)
    execution.add_argument("--execute-approved-cached-april", action="store_true")
    execution.add_argument("--execute-approved-cached-april-retry", action="store_true")
    execution.add_argument("--execute-approved-stage0-final", action="store_true")
    execution.add_argument("--execute-approved-stage0-final-retry", action="store_true")
    execution.add_argument("--execute-approved-stage0-memory-recovery", action="store_true")
    args = parser.parse_args()
    attempt_started = time.monotonic()
    final_execution = (args.execute_approved_stage0_final or args.execute_approved_stage0_final_retry
                       or args.execute_approved_stage0_memory_recovery)
    retry = args.execute_approved_cached_april_retry or final_execution
    prefix = ("snapshot_memory_recovery" if args.execute_approved_stage0_memory_recovery else
              "snapshot_final_retry" if args.execute_approved_stage0_final_retry else
              "snapshot_final" if final_execution else "snapshot_retry" if retry else "snapshot")
    total_seconds = 3600 if final_execution else 1800
    report_path = OUT / f"{prefix}_verification.json"
    receipt_path = OUT / f"{prefix}_parse_exception.json"
    if report_path.exists():
        raise FileExistsError("inspect prior snapshot evidence; no automatic retry")
    prior_seconds, retained_disk = 0, 0
    if retry:
        previous_prefixes = ("snapshot", "snapshot_retry") if final_execution else ("snapshot",)
        if args.execute_approved_stage0_final_retry or args.execute_approved_stage0_memory_recovery:
            previous_prefixes += ("snapshot_final",)
        if args.execute_approved_stage0_memory_recovery:
            previous_prefixes += ("snapshot_final_retry",)
        retained_files, recorded_disk = set(), 0
        for previous_prefix in previous_prefixes:
            previous_report = OUT / f"{previous_prefix}_verification.json"
            previous_receipt = OUT / f"{previous_prefix}_parse_exception.json"
            previous = json.loads(previous_report.read_text())
            closed = json.loads(previous_receipt.read_text())
            if closed["status"] != "CLOSED_NO_RETRY":
                raise ValueError("every prior attempt must be closed before a new experiment")
            prior_work = (ROOT / previous["private_evidence"]).resolve()
            if not prior_work.is_relative_to(PRIVATE.resolve()) or not prior_work.is_dir():
                raise ValueError("prior private evidence must be retained within Stage 0 scratch")
            retained_files.update(p for p in prior_work.rglob("*") if p.is_file())
            retained_files.update((previous_report, previous_receipt))
            prior_seconds += previous["resources"].get("accounted_processing_seconds", previous["resources"]["runtime_seconds"])
            recorded_disk += previous["resources"]["peak_additional_disk_bytes"]
        authoritative = json.loads((OUT / "parse_budget.json").read_text())
        if closed["reserved_rows"] != authoritative["reserved_rows"]:
            raise ValueError("prior attempt must be closed and reservations reconciled")
        retained_disk = max(recorded_disk, sum(p.stat().st_size for p in retained_files))
        if not 0 <= prior_seconds < total_seconds or not 0 <= retained_disk < 2 * GIB:
            raise LimitExceeded("prior experiment already exhausts runtime/disk allowance")
    run_id = datetime.now(timezone.utc).strftime(f"{prefix}-%Y%m%dT%H%M%S")
    work = PRIVATE / run_id
    work.mkdir(parents=True, exist_ok=False)
    guard = ResourceGuard(work, max_seconds=total_seconds - prior_seconds, max_disk=2 * GIB - retained_disk,
                          max_rss=128 * 1024**2 if final_execution else 2 * GIB,
                          min_available_ram=64 * 1024**2 if final_execution else 0,
                          extra_files=[report_path, receipt_path, OUT / "parse_budget.json"])
    guard.started = attempt_started
    runner_hash = digest(Path(__file__), guard.check)
    timestamp_helper_hash = digest(Path(__file__).with_name("stage0_followup.py"), guard.check)
    # Failed resource preflight must not leave an active source reservation.
    guard.start()
    old_field_limit = csv.field_size_limit()
    try:
        budget = ExceptionBudget(OUT / "parse_budget.json", receipt_path,
                                 ceiling=8_000_000 if final_execution else 5_000_000)
        save_json(report_path, {"run_id": run_id, "scope": SCOPE, "status": "RUNNING_NOT_COMPLETE",
                               "runner_code_sha256": runner_hash, "timestamp_helper_sha256": timestamp_helper_hash,
                               "source_snapshot_complete": False, "private_evidence": str(work.relative_to(ROOT))})
        ledger = SnapshotLedger(work / "ledger.sqlite")
        manifest = [json.loads(line) for line in (OUT / "zip_member_manifest.jsonl").read_text().splitlines()]
        csv.field_size_limit(65536)
        result = scan_snapshot(ROOT / "data/raw/202604-citibike-tripdata.zip", manifest, ledger, budget.reserve, guard.check)
        grid = ledger.snapshot_grid(result["source_snapshot_complete"])
        origins = evaluate_origins(grid)
        invariant = True
        for origin, outcome in zip(ORIGINS, origins):
            altered = {key: dict(cell, count=999999) if key[2] >= origin.isoformat() and cell["state"] == "COMPLETE"
                       else dict(cell) for key, cell in grid.items()}
            changed = evaluate_origins(altered, [origin])[0]
            invariant &= [r["prediction"] for r in outcome["predictions"]] == [r["prediction"] for r in changed["predictions"]]
        details = work / "diagnostic_origins.json"
        save_json(details, {"scope": SCOPE, "origins": origins,
            "grid": [dict(station=s, direction=d, hour_utc=h, **cell) for (s, d, h), cell in grid.items()]})
        positive = sum(o["eligible"] for o in origins)
        result.update(run_id=run_id, runner_code_sha256=runner_hash, timestamp_helper_sha256=timestamp_helper_hash,
            source_time_policy_version=TIMESTAMP_POLICY, policy_basis=POLICY_BASIS,
            provider_timezone_verified=False, historical_identity_validity="NOT_VERIFIED",
            station_service_state="NOT_VERIFIED", production_complete_window_proof="NOT_VERIFIED",
            replay_eligibility="NOT_EVALUATED_NO_EXTERNAL_FLOW_INFERENCE", models_trained=0,
            source_download_bytes=0, database_writes="PRIVATE_SQLITE_SCRATCH_ONLY_NO_POSTGRESQL",
            future_label_mutation_invariant=bool(invariant) if positive else None,
            future_label_mutation_status=("PASS_POSITIVE_SNAPSHOT_ORIGINS" if invariant else "FAIL") if positive
                else "NOT_VERIFIED_NO_ELIGIBLE_ORIGIN", eligible_origins=positive,
            origins=[{k: v for k, v in o.items() if k != "predictions"} for o in origins],
            private_evidence=str(work.relative_to(ROOT)), diagnostic_details_sha256=digest(details, guard.check),
            cumulative_reserved_rows=budget.budget["reserved_rows"], prior_reserved_rows=budget.initial,
            general_row_limit_unchanged=budget.budget["limit"], check_specific_row_ceiling=budget.ceiling,
            reservation_note="Unused portions of pre-reserved batches remain charged; no refunds")
        result["diagnostic_status"] = ("PASS_SOURCE_SNAPSHOT_ONLY" if result["source_snapshot_complete"]
            and result["eligible_origins"] and invariant else "BLOCKED")
        ledger.close()
        guard.check()
        if digest(Path(__file__), guard.check) != runner_hash:
            raise ValueError("diagnostic source changed during execution; no passing evidence may be issued")
        result["resources"] = guard.measurements()
        result["resources"].update(experiment_total_runtime_seconds=prior_seconds + result["resources"]["runtime_seconds"],
            cumulative_processing_ceiling_seconds=total_seconds,
            retained_previous_disk_charge_bytes=retained_disk,
            cumulative_peak_additional_disk_bound_bytes=retained_disk + result["resources"]["peak_additional_disk_bytes"])
        save_json(report_path, result)
        receipt = json.loads(budget.receipt.read_text())
        receipt.update(status="CLOSED_NO_RETRY", diagnostic_status=result["diagnostic_status"], run_id=run_id,
                       reserved_rows=budget.budget["reserved_rows"])
        save_json(budget.receipt, receipt)
        print(json.dumps({"run_id": run_id, "diagnostic_status": result["diagnostic_status"],
                          "eligible_origins": result["eligible_origins"], "parsed_rows": result["parsed_rows"],
                          "resources": result["resources"]}), flush=True)
        return 0 if result["diagnostic_status"] == "PASS_SOURCE_SNAPSHOT_ONLY" else 1
    finally:
        csv.field_size_limit(old_field_limit)
        guard.stop()


if __name__ == "__main__":
    raise SystemExit(main())
