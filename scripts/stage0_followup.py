"""Small Stage 0 probes. Range samples never prove complete archive integrity."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import shutil
import time
import urllib.request
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from scripts.stage0_audit import GIB, OUT, PRIVATE, ROOT, LimitExceeded, reserve_parse_rows, utc_candidates

TIMESTAMP_POLICY = "NY_WALL_PROVISIONAL_V1"
POLICY_BASIS = "OWNER_APPROVED_PROVISIONAL"
TARGET_DEFINITION = "KNOWN_ID_RECORDED_ENDPOINTS_V1"


def timestamp_endpoint(raw, timestamp_policy):
    """Preserve source text; candidate instants are audit data, not assigned folds."""
    if timestamp_policy != TIMESTAMP_POLICY:
        raise ValueError("an accepted source timezone policy is required")
    try:
        candidates = utc_candidates(raw)
        status = "UNAMBIGUOUS" if len(candidates) == 1 else "AMBIGUOUS_LOCAL_DST" if candidates else "NONEXISTENT_LOCAL_TIME"
    except (ValueError, TypeError):
        candidates, status = [], "MISSING_OR_INVALID_TIME"
    return {"raw": raw, "utc": candidates[0] if len(candidates) == 1 else None,
        "candidates_utc": candidates, "status": status, "source_time_policy_version": TIMESTAMP_POLICY,
        "policy_basis": POLICY_BASIS, "provider_timezone_verified": False}


def physical_hours(start, end):
    """Build bounded physical buckets in UTC, not repeated/skipped wall-clock labels."""
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("aware grid boundaries required")
    start, end = start.astimezone(timezone.utc), end.astimezone(timezone.utc)
    seconds = (end - start).total_seconds()
    if seconds <= 0 or seconds % 3600 or seconds > 336 * 3600 or any((start.minute, start.second, start.microsecond)):
        raise ValueError("grid must contain 1..336 aligned physical hours")
    return [start + timedelta(hours=n) for n in range(int(seconds // 3600))]


def seasonal_prediction(grid, station, direction, origin, horizon):
    """No-fit UTC-week baseline; return None when its pre-origin input is incomplete."""
    if origin.tzinfo is None or not 1 <= horizon <= 24:
        raise ValueError("aware origin and horizon 1..24 required")
    history = (origin.astimezone(timezone.utc) + timedelta(hours=horizon - 1 - 168)).isoformat()
    bucket = grid.get((station, direction, history))
    return bucket["count"] if bucket and eligible_window([bucket["state"]]) else None


def eligible_window(states):
    return bool(states) and all(x == "COMPLETE" for x in states)


def evaluation_denominator(states):
    return sum(x == "COMPLETE" for x in states)


def validated_station_intervals(station_validity):
    """Require caller-supplied, evidence-linked validity; never derive it from trips."""
    if not isinstance(station_validity, dict) or not station_validity:
        raise ValueError("explicit station-validity evidence is required before source processing")
    result = {}
    for station, versions in station_validity.items():
        if not isinstance(station, str) or not station.strip() or not versions:
            raise ValueError("station-validity evidence requires string IDs and bounded versions")
        intervals = []
        for version in versions:
            start = datetime.fromisoformat(version["valid_from_utc"])
            end = datetime.fromisoformat(version["valid_to_utc"])
            evidence = version.get("source_evidence_hash", "")
            if (start.tzinfo is None or end.tzinfo is None or start >= end
                    or not version.get("station_version") or not isinstance(evidence, str)
                    or len(evidence) != 64 or any(c not in "0123456789abcdefABCDEF" for c in evidence)):
                raise ValueError("station-validity intervals need bounds, a version and an evidence hash")
            intervals.append(dict(version, start=start.astimezone(timezone.utc), end=end.astimezone(timezone.utc)))
        intervals.sort(key=lambda item: item["start"])
        if any(a["end"] > b["start"] for a, b in zip(intervals, intervals[1:])):
            raise ValueError("overlapping station-validity evidence requires explicit reconciliation")
        result[station] = intervals
    return result


def quality_probe(rows, cohort, source_complete, timestamp_policy=None, hours=None, *, station_validity=None):
    """Return known-ID station-hours together with private quality and replay-candidate accounting.

    Source completeness is supplied evidence, never inferred from these rows. Inputs
    must have unique provenance and reconciled ride IDs; this is not Stage 1 deduplication.
    shortcut: retain audit records in memory for bounded slices; stream the ledger
    before using this path for an authorized full-archive verification.
    """
    validity = validated_station_intervals(station_validity)
    if timestamp_policy is not None and timestamp_policy != TIMESTAMP_POLICY:
        raise ValueError("an accepted source timezone policy is required")
    if not set(cohort) <= validity.keys():
        raise ValueError("every cohort station requires explicit station-validity evidence")
    if type(source_complete) is not bool:
        raise ValueError("source completeness must be explicitly true or false")
    if hours is not None:
        hours = list(hours)
        if any(h.tzinfo is None or h.minute or h.second or h.microsecond for h in hours):
            raise ValueError("quality grid requires aligned, aware hours")
    events, observed_hours = [], set()
    unassigned, quarantined, replay = [], [], []
    seen_rows, seen_rides = set(), set()
    for row in rows:
        provenance = {key: row.get(key) for key in ("source_manifest_id", "source_member", "source_row_number")}
        if (not all(isinstance(provenance[k], str) and provenance[k] for k in ("source_manifest_id", "source_member"))
                or type(provenance["source_row_number"]) is not int or provenance["source_row_number"] < 1):
            raise ValueError("each input row requires manifest/member/row provenance")
        source_key = tuple(provenance.values())
        ride_id = row.get("ride_id")
        if source_key in seen_rows or (ride_id and ride_id in seen_rides):
            raise ValueError("duplicate provenance or ride IDs must be reconciled before this probe")
        seen_rows.add(source_key)
        if ride_id:
            seen_rides.add(ride_id)
        endpoints = []
        for side, field, direction in [("start", "started_at", "departures"), ("end", "ended_at", "arrivals")]:
            raw = row.get(field, "")
            if timestamp_policy is None and datetime.fromisoformat(raw).tzinfo is None:
                raise ValueError("an accepted source timezone policy is required")
            endpoint = timestamp_endpoint(raw, timestamp_policy or TIMESTAMP_POLICY)
            candidates = endpoint["candidates_utc"]
            station = row.get(f"{side}_station_id")
            if station is None or (isinstance(station, str) and not station.strip()):
                assignment = "MISSING_STATION_ID"
            elif not isinstance(station, str):
                assignment = "INVALID_STATION_ID"
            elif station not in validity:
                assignment = "UNKNOWN_STATION_ID"
            elif endpoint["utc"] is None:
                assignment = "KNOWN_ID_TIME_UNRESOLVED"
            else:
                instant = datetime.fromisoformat(endpoint["utc"])
                assignment = "VALID" if any(v["start"] <= instant < v["end"] for v in validity[station]) else "OUTSIDE_STATION_VALIDITY"
            known = assignment in {"VALID", "KNOWN_ID_TIME_UNRESOLVED"}
            if known and not candidates and hours is None:
                raise ValueError("unbounded/nonexistent event time requires partition-level quarantine")
            buckets = [datetime.fromisoformat(x).replace(minute=0, second=0, microsecond=0).isoformat() for x in candidates]
            observed_hours.update(buckets)
            entry = {"provenance": dict(provenance, direction=direction), "ride_id_raw": ride_id,
                "station_id_raw": station, "station_name_raw": row.get(f"{side}_station_name"),
                "latitude_raw": row.get(f"{side}_lat"), "longitude_raw": row.get(f"{side}_lng"),
                "assignment_status": assignment, "timestamp": endpoint, "candidate_buckets_utc": buckets,
                "time_bucket_utc": buckets[0] if endpoint["utc"] else "UNKNOWN_TIME",
                "rideable_type": row.get("rideable_type") or "UNKNOWN_TYPE",
                "identity_evidence_hashes": [v["source_evidence_hash"] for v in validity.get(station, [])],
                "reason_codes": ([assignment] if not known else [])
                    + ([endpoint["status"]] if endpoint["utc"] is None else []),
                "invalid_duration": False}
            if not known:
                unassigned.append(entry)
            endpoints.append(entry)
        start, end = (e["timestamp"]["utc"] for e in endpoints)
        invalid_duration = bool(start and end and datetime.fromisoformat(end) <= datetime.fromisoformat(start))
        for entry in endpoints:
            entry["invalid_duration"] = invalid_duration
            if invalid_duration:
                entry["reason_codes"].append("INVALID_DURATION")
            if entry["timestamp"]["utc"] is None or invalid_duration:
                quarantined.append(entry)
        candidate = not invalid_duration and all(e["assignment_status"] == "VALID" for e in endpoints)
        replay.append({"provenance": provenance, "eligible": candidate,
            "boundary": ["INTERNAL" if e["station_id_raw"] in cohort else "EXTERNAL" for e in endpoints] if candidate else None,
            "scope": "linked identity/time candidate only; origin boundary and replay conservation not evaluated"})
        events.extend(endpoints)
    grid_hours = {h.astimezone(timezone.utc).isoformat() for h in hours} if hours is not None else observed_hours
    result, incomplete = {}, defaultdict(set)
    for station in cohort:
        for direction in ("departures", "arrivals"):
            for hour in grid_hours:
                start = datetime.fromisoformat(hour)
                identified = any(v["start"] <= start and start + timedelta(hours=1) <= v["end"] for v in validity[station])
                key = station, direction, hour
                result[key] = {"count": 0, "state": "COMPLETE" if source_complete and identified else "PARTIAL_SOURCE"}
                if not identified:
                    incomplete[key].add("STATION_VALIDITY_UNVERIFIED")
    for entry in events:
        station, direction = entry["station_id_raw"], entry["provenance"]["direction"]
        if entry["assignment_status"] not in {"VALID", "KNOWN_ID_TIME_UNRESOLVED"} or station not in cohort:
            continue
        buckets = entry["candidate_buckets_utc"]
        if entry["timestamp"]["utc"] is None or entry["invalid_duration"]:
            # Validity evidence must never choose a DST fold, even if only one candidate fits.
            for hour in set(buckets) & grid_hours if buckets else grid_hours:
                key = station, direction, hour
                result[key]["state"] = "PARTIAL_SOURCE"
                incomplete[key].add("INVALID_DURATION" if entry["invalid_duration"] else entry["timestamp"]["status"])
        elif buckets[0] in grid_hours:
            result[station, direction, buckets[0]]["count"] += 1
    for value in result.values():
        if value["state"] != "COMPLETE":
            value["count"] = None
    by_direction = {}
    by_time_type = defaultdict(lambda: {"source_endpoints": 0, "unassigned_endpoints": 0})
    for direction in ("departures", "arrivals"):
        entries = [e for e in events if e["provenance"]["direction"] == direction]
        missing = sum(e["assignment_status"] not in {"VALID", "KNOWN_ID_TIME_UNRESOLVED"} for e in entries)
        by_direction[direction] = {"source_endpoints": len(entries), "unassigned_endpoints": missing,
            "unassigned_rate": missing / len(entries) if entries else None,
            "known_out_of_cohort_endpoints": sum(e["assignment_status"] == "VALID" and not e["invalid_duration"]
                and e["station_id_raw"] not in cohort for e in entries),
            "accepted_cohort_endpoints": sum(e["assignment_status"] == "VALID" and not e["invalid_duration"]
                and e["station_id_raw"] in cohort for e in entries),
            "quarantined_known_endpoints": sum(e["assignment_status"] == "KNOWN_ID_TIME_UNRESOLVED"
                or (e["assignment_status"] == "VALID" and e["invalid_duration"]) for e in entries)}
        for e in entries:
            group = by_time_type[direction, e["time_bucket_utc"], e["rideable_type"]]
            group["source_endpoints"] += 1
            group["unassigned_endpoints"] += e["assignment_status"] not in {"VALID", "KNOWN_ID_TIME_UNRESOLVED"}
    return dict(station_hours=result, target_definition_version=TARGET_DEFINITION,
        source_time_policy_version=TIMESTAMP_POLICY, policy_basis=POLICY_BASIS, provider_timezone_verified=False,
        unassigned_endpoints=unassigned,
        quarantined_endpoints=quarantined, replay_candidates=replay,
        incomplete_reasons={key: sorted(flags) for key, flags in incomplete.items()},
        quality_summary={"source_complete": source_complete, "scope": "supplied input rows, not inferred full-month coverage",
            "accounting_basis": "unique manifest/member/row and nonempty ride IDs; duplicates require upstream reconciliation",
            "by_direction": by_direction, "by_time_and_type": [dict(direction=d, time_bucket_utc=t,
                rideable_type=r, **counts, unassigned_rate=counts["unassigned_endpoints"] / counts["source_endpoints"])
                for (d, t, r), counts in sorted(by_time_type.items())]})


def april_origin_rejections(rows, origins, *, station_validity=None):
    """A partial sample may disprove completeness, but can never approve it."""
    required = defaultdict(list)
    reasons = [defaultdict(set) for _ in origins]
    for index, origin in enumerate(origins):
        for direction in ("departures", "arrivals"):
            for lead in range(1, 25):
                for role, offset in (("history", -168), ("target", 0)):
                    hour = origin + timedelta(hours=lead - 1 + offset)
                    required[direction, hour.isoformat()].append((index, role, lead))
    audit = quality_probe(rows, {"5276.04"}, False, timestamp_policy=TIMESTAMP_POLICY,
        hours=[datetime.fromisoformat(h) for h in sorted({hour for _, hour in required})],
        station_validity=station_validity)
    for (_, direction, hour), flags in audit["incomplete_reasons"].items():
        for index, role, lead in required.get((direction, hour), ()):
            reasons[index][role, direction, lead].update(flags)
    result = []
    for origin, cells in zip(origins, reasons):
        affected_leads = defaultdict(list)
        reason_counts = Counter()
        for (role, direction, lead), flags in sorted(cells.items()):
            affected_leads[f"{role}_{direction}"].append(lead)
            reason_counts.update(flags)
        result.append({"origin_utc": origin.isoformat(),
            "target_definition_version": TARGET_DEFINITION,
            "status": "DISQUALIFIED_BY_SAMPLE_WITNESS" if cells else "NOT_DISQUALIFIED_BY_SAMPLE",
            "source_completeness": "NOT_VERIFIED", "required_history_cells": 48, "required_target_cells": 48,
            "excluded_history_cells": sum(role == "history" for role, _, _ in cells),
            "excluded_target_cells": sum(role == "target" for role, _, _ in cells),
            "affected_leads": dict(affected_leads), "reason_cell_counts": dict(reason_counts)})
    return result


def april_precheck(*, station_validity=None):
    """Bounded rejection-only scan; never opens or certifies the monthly archive."""
    validated_station_intervals(station_validity)
    import psutil
    from scripts.stage0_audit import digest

    started = time.monotonic()
    output = OUT / "april_precheck.json"
    if output.exists():
        raise ValueError("April precheck evidence exists; preserve it instead of repeating source parsing")
    sample = PRIVATE / "2026-04-sample.csv"
    process = psutil.Process()
    free_before = shutil.disk_usage(ROOT).free

    def guard():
        if time.monotonic() - started > 1800:
            raise LimitExceeded("April precheck runtime ceiling")
        if process.memory_info().peak_wset > 2 * GIB:
            raise LimitExceeded("April precheck peak RSS ceiling")
        if shutil.disk_usage(ROOT).free - 1024**2 < 10 * GIB:
            raise LimitExceeded("April precheck pending-write disk reserve")

    guard()
    sample_hash = digest(sample, guard)
    provenance = next(x for x in json.loads((OUT / "source_sample_audit.json").read_text())
        if x["sample_sha256"] == sample_hash)
    budget_before = json.loads((OUT / "parse_budget.json").read_text())
    reserve_parse_rows(100000)
    quality = Counter()

    def rows():
        with sample.open(encoding="utf-8", newline="") as source:
            for row in itertools.islice(csv.DictReader(source), 100000):
                quality["rows"] += 1
                if quality["rows"] % 1000 == 0:
                    guard()
                for side in ("start", "end"):
                    quality[f"missing_{side}_station"] += not (row.get(f"{side}_station_id") or "").strip()
                yield dict(row, source_manifest_id=provenance["zip_sha256"],
                    source_member=provenance["sample_member"], source_row_number=quality["rows"])

    origins = [datetime(2026, 4, 15, 4, tzinfo=timezone.utc) + timedelta(days=d) for d in range(7)]
    rejected = april_origin_rejections(rows(), origins, station_validity=station_validity)
    all_rejected = all(r["status"] == "DISQUALIFIED_BY_SAMPLE_WITNESS" for r in rejected)
    guard()
    report = {"status": "BLOCKED" if all_rejected else "FULL_ARCHIVE_CHECK_REQUIRED",
        "source_time_policy_version": TIMESTAMP_POLICY, "policy_basis": POLICY_BASIS,
        "provider_timezone_verified": False, "station_id": "5276.04", "directions": ["departures", "arrivals"],
        "scope": "Rejection-only witnesses from first at most 100000 retained April sample rows",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(), "sample_sha256": sample_hash,
        "source_zip_sha256": provenance["zip_sha256"], "source_member": provenance["sample_member"],
        "source_sample_row_range": [1, quality["rows"]], "sample_quality": dict(quality),
        "origins": rejected, "all_candidates_disqualified": all_rejected,
        "archive_opened": False, "source_completeness": "NOT_VERIFIED", "source_partition_coverage": "NOT_VERIFIED",
        "models_trained": 0, "source_download_bytes": 0, "predictions_issued": 0, "metric": None,
        "budget_before": budget_before, "budget_after": json.loads((OUT / "parse_budget.json").read_text()),
        "owner_authorized_cumulative_ceiling_this_check": 5000000,
        "resource": {"seconds": time.monotonic() - started, "peak_rss_bytes": process.memory_info().peak_wset,
            "peak_method": "Windows native peak_wset", "free_disk_before": free_before,
            "free_disk_after": shutil.disk_usage(ROOT).free, "max_additional_disk_bytes": 2 * GIB},
        "stop_reason": "All seven fixed origins have uncertain required history/labels; stop before full archive scan"
            if all_rejected else "A sample cannot establish completeness; full archive and source-partition checks still required"}
    payload = json.dumps(report, indent=2) + "\n"
    if len(payload.encode("utf-8")) > 1024**2:
        raise LimitExceeded("April precheck evidence exceeds reserved output space")
    output.write_text(payload, encoding="utf-8", newline="\n")
    print(json.dumps(report))


class ZipRangeReader(io.RawIOBase):
    """Seekable, ETag-pinned official ZIP access with a small session byte cap."""

    def __init__(self, url, size, etag, report, budget):
        self.url, self.size, self.etag = url, size, etag
        self.report, self.budget = report, budget
        self.position = 0
        self.cache = {}
        self.started = time.monotonic()
        self.requested = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = offset + (self.position if whence == 1 else self.size if whence == 2 else 0)
        if self.position < 0:
            raise ValueError("negative ZIP position")
        return self.position

    def read(self, size=-1):
        if size < 0:
            size = self.size - self.position
        if self.position >= self.size or size == 0:
            return b""
        output = bytearray()
        while size and self.position < self.size:
            if time.monotonic() - self.started > 120:
                raise LimitExceeded("archive range probe exceeded 120 seconds")
            block = self.position // (1024**2)
            if block not in self.cache:
                start = block * 1024**2
                end = min(start + 1024**2, self.size) - 1
                count = end - start + 1
                if self.requested + count > 4 * 1024**2:
                    raise LimitExceeded("archive range probe exceeded 4 MiB")
                if self.budget["reserved_bytes"] + count > self.budget["limit_bytes"]:
                    raise LimitExceeded("cumulative source budget exhausted")
                self.requested += count
                self.budget["reserved_bytes"] += count
                (OUT / "source_budget.json").write_text(json.dumps(self.budget, indent=2) + "\n", encoding="utf-8", newline="\n")
                request = urllib.request.Request(self.url, headers={"Range": f"bytes={start}-{end}",
                    "If-Match": self.etag, "User-Agent": "BikePortfolioStage0/1.0"})
                record = {"start": start, "end": end, "requested_bytes": count, "status": "NOT_VERIFIED"}
                self.report.append(record)
                with urllib.request.urlopen(request, timeout=10) as response:
                    if (response.status != 206 or response.headers.get("ETag") != self.etag
                            or response.headers.get("Content-Range") != f"bytes {start}-{end}/{self.size}"):
                        raise ValueError("ZIP object identity or range changed")
                    data = bytearray()
                    while len(data) < count:
                        if time.monotonic() - self.started > 120:
                            raise LimitExceeded("archive range probe deadline")
                        part = response.read1(min(65536, count - len(data)))
                        if not part:
                            raise ValueError("range response ended early")
                        self.budget["received_bytes"] += len(part)
                        data.extend(part)
                    self.cache[block] = bytes(data)
                    record.update(status="RANGE_BYTES_VERIFIED", sha256=hashlib.sha256(data).hexdigest(), etag=self.etag)
            data = self.cache[block]
            offset = self.position - block * 1024**2
            part = data[offset:offset + size]
            output.extend(part)
            self.position += len(part)
            size -= len(part)
        return bytes(output)


def source_probe(early_members=False):
    evidence_path = OUT / "dst_range_probe.json"
    records = json.loads(evidence_path.read_text()) if evidence_path.exists() else []
    metadata = json.loads((OUT / "resume_object_metadata.json").read_text())
    budget = json.loads((OUT / "source_budget.json").read_text())
    PRIVATE.mkdir(parents=True, exist_ok=True)
    for meta in metadata:
        previous_attempts = sum(len(x["attempts"]) for x in records if x["url"] == meta["url"])
        if previous_attempts >= 2:
            raise LimitExceeded("two follow-up archive attempts already recorded; no automatic retry")
        row = {"url": meta["url"], "status": "NOT_VERIFIED", "attempts": [], "whole_archive_integrity": "NOT_VERIFIED",
               "selection": "lexicographic_first_member" if early_members else "first_stored_member"}
        records.append(row)
        for attempt in range(1, min(2 if early_members else 3, 3 - previous_attempts)):
            entry = {"number": attempt, "ranges": []}
            row["attempts"].append(entry)
            try:
                if meta.get("status") != 200:
                    raise ValueError("HEAD did not establish archive identity")
                headers = meta["headers"]
                remote = ZipRangeReader(meta["url"], int(headers["Content-Length"]), headers["ETag"], entry["ranges"], budget)
                with zipfile.ZipFile(remote) as archive:
                    infos = [x for x in archive.infolist() if x.filename.endswith(".csv") and not x.filename.startswith("__MACOSX/")]
                    info = min(infos, key=lambda x: x.filename) if early_members else infos[0]
                    from scripts.stage0_audit import validate_member
                    validate_member(info)
                    row.update(sample_member=info.filename, member_uncompressed_size=info.file_size)
                    reserve_parse_rows(5000)
                    quality = Counter()
                    raw_rows = []
                    with archive.open(info) as source:
                        reader = csv.DictReader(io.TextIOWrapper(source, encoding="utf-8-sig"))
                        row["header"] = reader.fieldnames
                        for item in itertools.islice(reader, 5000):
                            raw_rows.append(item)
                            quality["rows"] += 1
                            for field in ("started_at", "ended_at"):
                                value = item.get(field, "")
                                quality[f"date_{value[:10]}"] += 1
                                if value.startswith("2025-11-02 01:") or value.startswith("2026-03-08 02:"):
                                    quality[f"{field}_dst_sensitive"] += 1
                                if value.startswith("2025-11-02") or value.startswith("2026-03-08"):
                                    quality[f"{field}_transition_hour_{value[11:13]}"] += 1
                                if value:
                                    quality["offset_fields" if datetime.fromisoformat(value).tzinfo else "naive_fields"] += 1
                month = meta["url"].rsplit("/", 1)[-1][:6]
                path = PRIVATE / f"{month}-range-sample{'-early' if early_members else ''}.csv"
                if path.exists():
                    raise ValueError("sample path already exists; do not overwrite")
                if shutil.disk_usage(ROOT).free - 16 * 1024**2 < 10 * GIB:
                    raise LimitExceeded("sample disk reserve")
                with path.open("x", encoding="utf-8", newline="") as dest:
                    writer = csv.DictWriter(dest, fieldnames=row["header"])
                    writer.writeheader()
                    writer.writerows(raw_rows)
                row.update(status="PARTIAL_SOURCE_SAMPLE", quality=dict(quality), sample_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           timezone_semantics="NOT_VERIFIED", member_crc="NOT_VERIFIED", sample_rows=5000)
                entry["status"] = "PASS_BOUNDED_SAMPLE_ONLY"
                break
            except (OSError, ValueError, zipfile.BadZipFile, LimitExceeded) as exc:
                entry.update(status="FAILED", error_type=type(exc).__name__, reason=str(exc))
                if isinstance(exc, LimitExceeded):
                    break
            finally:
                (OUT / "source_budget.json").write_text(json.dumps(budget, indent=2) + "\n", encoding="utf-8", newline="\n")
                (OUT / "dst_range_probe.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(json.dumps({"url": row["url"], "status": row["status"], "attempts": len(row["attempts"])}), flush=True)


def spike_probe():
    """Exercise admitted raw bytes/columnar path and fail closed before UTC use."""
    import duckdb
    import polars as pl
    import psutil

    started = time.perf_counter()
    sample = PRIVATE / "202511-range-sample-early.csv"
    reserve_parse_rows(5000)
    with sample.open(encoding="utf-8", newline="") as source:
        rows = list(itertools.islice(csv.DictReader(source), 5000))
    activity = Counter()
    missing = Counter()
    for row in rows:
        # November is inside the proposed training block, never use March here.
        for side in ("start", "end"):
            station = row.get(f"{side}_station_id", "")
            if station:
                activity[station] += 1
            else:
                missing[side] += 1
    candidates = [s for s, n in activity.most_common() if n >= 10][:20]
    report = {
        "status": "BLOCKED", "real_source_rows": len(rows), "models_trained": 0,
        "input_sha256": hashlib.sha256(sample.read_bytes()).hexdigest(),
        "source_complete": False, "source_timezone": "NOT_VERIFIED",
        "cohort_feasibility": {"scope": "November 2025 training-period sample only",
            "provisional_activity_threshold": 10, "candidate_stations_max": 20,
            "candidate_stations_found": len(candidates), "raw_distinct_station_ids": len(activity),
            "missing_endpoints": dict(missing), "full_training_coverage": "NOT_VERIFIED",
            "frozen_cohort": False},
        "time_slice_hours_admitted": 0,
    }
    try:
        timestamp_endpoint(rows[0]["started_at"], None)
    except ValueError as exc:
        report["utc_guard"] = {"status": "PASS_FAIL_CLOSED", "reason": str(exc)}
    else:
        raise AssertionError("naive real timestamps were unexpectedly admitted without source-time evidence")
    frame = pl.DataFrame(rows)
    output = PRIVATE / "followup_spike.parquet"
    if shutil.disk_usage(ROOT).free - 16 * 1024**2 < 10 * GIB:
        raise LimitExceeded("spike disk reserve")
    t0 = time.perf_counter()
    frame.write_parquet(output)
    count = duckdb.sql(f"SELECT count(*) FROM read_parquet('{output.as_posix()}')").fetchone()[0]
    assert count == len(rows)
    report["resource_probe"] = {"scope": "5000-row real source raw-to-Parquet-to-DuckDB slice",
        "rows_reconciled": count, "columnar_seconds": time.perf_counter() - t0,
        "output_bytes": output.stat().st_size, "rss_bytes": psutil.Process().memory_info().rss,
        "free_disk_bytes": shutil.disk_usage(ROOT).free,
        "full_member_throughput": "NOT_VERIFIED"}
    report["total_seconds"] = time.perf_counter() - started
    report["not_run"] = ["UTC station-hour aggregation", "origin features", "seasonal baseline prediction", "replay"]
    (OUT / "followup_spike.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report))


def approved_spike(*, station_validity=None):
    """Exercise approved UTC conversion without promoting partial samples to demand."""
    validated_station_intervals(station_validity)
    import duckdb
    import polars as pl
    import psutil

    started = time.perf_counter()
    sample = PRIVATE / "202511-range-sample-early.csv"
    paths = [PRIVATE / "approved_timestamp_rows.parquet", PRIVATE / "approved_station_hours.parquet"]
    report_path = OUT / "approved_timestamp_spike.json"
    if any(p.exists() for p in [*paths, report_path]):
        raise ValueError("approved spike output exists; preserve it rather than overwrite evidence")
    free_before = shutil.disk_usage(ROOT).free
    if free_before - 32 * 1024**2 < 10 * GIB:
        raise LimitExceeded("spike pending-write disk reserve")
    sample_hash = hashlib.sha256(sample.read_bytes()).hexdigest()
    provenance = next(x for x in json.loads((OUT / "dst_range_probe.json").read_text())
        if x.get("sample_sha256") == sample_hash)
    reserve_parse_rows(5000)
    with sample.open(encoding="utf-8", newline="") as source:
        rows = [dict(row, source_manifest_id=provenance["sample_sha256"], source_member=provenance["sample_member"],
            source_row_number=n) for n, row in enumerate(itertools.islice(csv.DictReader(source), 5000), 1)]
    activity = Counter(s for r in rows for s in (r["start_station_id"], r["end_station_id"]) if s)
    cohort = {s for s, count in activity.most_common() if count >= 10}
    cohort = set(sorted(cohort, key=lambda s: (-activity[s], s))[:20])
    start = datetime(2025, 11, 1, 4, tzinfo=timezone.utc)
    hours = physical_hours(start, start + timedelta(hours=336))
    canonical, classifications, quarantine_keys = [], Counter(), set()
    for row_number, row in enumerate(rows, 1):
        item = dict(row, source_row_number=row_number, source_sample_sha256=sample_hash,
            source_archive_url=provenance["url"], source_member=provenance["sample_member"],
            source_time_policy_version=TIMESTAMP_POLICY, policy_basis=POLICY_BASIS,
            provider_timezone_verified=False)
        for side, field, direction in [("start", "started_at", "departures"), ("end", "ended_at", "arrivals")]:
            endpoint = timestamp_endpoint(row[field], TIMESTAMP_POLICY)
            classifications[endpoint["status"]] += 1
            item[field + "_utc"] = endpoint["utc"]
            item[field + "_status"] = endpoint["status"]
            item[field + "_candidates_utc"] = json.dumps(endpoint["candidates_utc"])
            if endpoint["status"] == "AMBIGUOUS_LOCAL_DST":
                for candidate in endpoint["candidates_utc"]:
                    hour = datetime.fromisoformat(candidate).replace(minute=0, second=0, microsecond=0).isoformat()
                    quarantine_keys.add((row[f"{side}_station_id"], direction, hour))
        canonical.append(item)
    quality_audit = quality_probe(rows, cohort, False, timestamp_policy=TIMESTAMP_POLICY, hours=hours,
        station_validity=station_validity)
    grid = quality_audit["station_hours"]
    for item, candidate in zip(canonical, quality_audit["replay_candidates"]):
        item["replay_candidate"] = candidate["eligible"]
    assert len(grid) == len(cohort) * 2 * 336
    assert all(b["state"] == "PARTIAL_SOURCE" and b["count"] is None for b in grid.values())
    assert all(grid[key]["count"] is None for key in quarantine_keys if key in grid)
    assert classifications["AMBIGUOUS_LOCAL_DST"] == 24
    frame = pl.DataFrame(canonical)
    frame.write_parquet(paths[0])
    station_hours = pl.DataFrame([dict(station_id=s, direction=d, bucket_start_utc=datetime.fromisoformat(h),
        count=b["count"], state=b["state"], ambiguous_local_dst=(s, d, h) in quarantine_keys,
        source_time_policy_version=TIMESTAMP_POLICY,
        policy_basis=POLICY_BASIS, provider_timezone_verified=False) for (s, d, h), b in sorted(grid.items())])
    station_hours.with_columns(pl.col("count").cast(pl.Int64)).write_parquet(paths[1])
    with duckdb.connect() as connection:
        canonical_count = connection.execute("SELECT count(*) FROM read_parquet(?)", [str(paths[0])]).fetchone()[0]
        total, complete, known = connection.execute(
            "SELECT count(*), count(*) FILTER (WHERE state='COMPLETE'), count(count) FROM read_parquet(?)",
            [str(paths[1])]).fetchone()
    assert canonical_count == len(rows) and total == len(grid) and complete == known == 0
    origin = datetime(2025, 11, 10, 4, tzinfo=timezone.utc)
    predictions = [seasonal_prediction(grid, s, d, origin, h)
        for s in sorted(cohort) for d in ("departures", "arrivals") for h in range(1, 25)]
    target_states = [grid[s, d, (origin + timedelta(hours=h)).isoformat()]["state"]
        for s in sorted(cohort) for d in ("departures", "arrivals") for h in range(24)]
    assert all(p is None for p in predictions) and evaluation_denominator(target_states) == 0
    report = {
        "status": "CONDITIONAL_PASS", "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "target_definition_version": TARGET_DEFINITION, "quality_summary": quality_audit["quality_summary"],
        "source_time_policy_version": TIMESTAMP_POLICY, "policy_basis": POLICY_BASIS,
        "provider_timezone_verified": False, "source_complete": False,
        "real_source_rows": len(rows), "models_trained": 0, "source_download_bytes_this_run": 0,
        "provenance": {"sample_sha256": sample_hash, "archive_url": provenance["url"],
            "member": provenance["sample_member"], "whole_archive_integrity": "NOT_VERIFIED"},
        "endpoint_classification": dict(classifications),
        "ambiguous_endpoint_denominator": 2 * len(rows),
        "ambiguous_endpoint_percent_sample_only": 100 * classifications["AMBIGUOUS_LOCAL_DST"] / (2 * len(rows)),
        "candidate_station_direction_hour_keys": len(quarantine_keys),
        "candidate_keys_inside_cohort": sum(s in cohort for s, _, _ in quarantine_keys),
        "ambiguous_assigned_offsets": 0,
        "trips_without_identity_time_replay_candidate": sum(not x["replay_candidate"] for x in canonical),
        "replay_eligibility_scope": "identity/time screening only, not conservation or origin-boundary admission",
        "replay_run": False,
        "grid": {"start_utc": start.isoformat(), "end_exclusive_utc": (start + timedelta(hours=336)).isoformat(),
            "physical_hours": len(hours), "stations": len(cohort), "directions": 2,
            "station_direction_hours": total, "complete_buckets": complete, "known_counts": known,
            "reason": "All counts NULL because the pinned sample is not complete-source coverage"},
        "origin_baseline": {"origin_utc": origin.isoformat(), "horizons": "1..24 physical UTC hours",
            "method": "target UTC bucket minus 168 physical hours; complete pre-origin input only",
            "attempted_predictions": len(predictions), "eligible_predictions": sum(p is not None for p in predictions),
            "evaluation_denominator": evaluation_denominator(target_states), "metric": None,
            "positive_real_source_baseline": "NOT_VERIFIED",
            "reason": "Partial-source history and labels are excluded, not zero-filled"},
        "cohort": {"selection": "November training-period sample activity >=10 endpoints; maximum 20",
            "frozen": False, "full_history_adequacy": "NOT_VERIFIED"},
        "resource": {"seconds_excluding_imports": time.perf_counter() - started,
            "rss_bytes_at_end_not_peak": psutil.Process().memory_info().rss,
            "private_output_bytes": sum(p.stat().st_size for p in paths),
            "free_disk_before": free_before, "free_disk_after": shutil.disk_usage(ROOT).free,
            "full_member_throughput": "NOT_VERIFIED"},
        "private_outputs": [{"path": p.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in paths],
        "remaining_stage0_condition": "Positive eligible real-source seasonal baseline needs verified complete source hours; no such coverage is established by these samples",
    }
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-probe", action="store_true")
    parser.add_argument("--early-members", action="store_true")
    parser.add_argument("--spike", action="store_true")
    parser.add_argument("--approved-spike", action="store_true")
    parser.add_argument("--april-precheck", action="store_true")
    args = parser.parse_args()
    if args.source_probe:
        source_probe(args.early_members)
    if args.spike:
        spike_probe()
    if args.approved_spike or args.april_precheck:
        import os
        import threading

        watchdog = threading.Timer(1800, lambda: os._exit(124))
        watchdog.daemon = True
        watchdog.start()
        try:
            approved_spike() if args.approved_spike else april_precheck()
        finally:
            watchdog.cancel()
