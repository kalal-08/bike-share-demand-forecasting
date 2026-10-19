"""Bounded, opt-in Stage 0 source inspection; never writes to PostgreSQL.

Public evidence contains metadata and aggregate quality counts only. Source
bytes and sampled trip rows stay in ignored local storage. Listing success
does not authenticate archive integrity or naive timestamp timezone semantics.
"""

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import os
import platform
import shutil
import subprocess
import time
import threading
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v2/stage0"
PRIVATE = ROOT / "data/v2/stage0"
SOURCE = "https://s3.amazonaws.com/tripdata"
NY = ZoneInfo("America/New_York")
GIB = 1024**3


class LimitExceeded(RuntimeError):
    pass


def copy_bounded(source, target, remaining_bytes, guard):
    """Never write beyond remaining budget, including a partial transfer."""
    count = 0
    with target.open("wb") as dest:
        while True:
            guard()
            if count == remaining_bytes:
                raise LimitExceeded("source download budget reached")
            chunk = source.read(min(1024**2, remaining_bytes - count))
            if not chunk:
                return count
            if count + len(chunk) > remaining_bytes:
                raise LimitExceeded("source download budget exceeded")
            if shutil.disk_usage(target.parent).free - len(chunk) < 10 * GIB:
                raise LimitExceeded("pending write would breach disk reserve")
            dest.write(chunk)
            count += len(chunk)


def validate_member(info, max_ratio=200, max_size=8 * GIB):
    path = PurePosixPath(info.filename.replace("\\", "/"))
    if path.is_absolute() or ".." in path.parts or ":" in info.filename:
        raise ValueError("unsafe ZIP member path")
    if info.file_size > max_size or info.file_size / max(info.compress_size, 1) > max_ratio:
        raise ValueError("ZIP decompression limit exceeded")


def utc_candidates(raw):
    """Return candidates under an explicit *hypothetical* New York policy."""
    value = datetime.fromisoformat(raw)
    if value.tzinfo:
        return [value.astimezone(timezone.utc).isoformat()]
    found = set()
    for fold in (0, 1):
        aware = value.replace(tzinfo=NY, fold=fold)
        utc = aware.astimezone(timezone.utc)
        if utc.astimezone(NY).replace(tzinfo=None) == value:
            found.add(utc.isoformat())
    return sorted(found)


def local_day_hours(day):
    start = datetime.fromisoformat(day).replace(tzinfo=NY)
    end = start + timedelta(days=1)
    return int((end.astimezone(timezone.utc) - start.astimezone(timezone.utc)).total_seconds() / 3600)


def bucket_quality(*, source_complete, unresolved_events):
    if not source_complete:
        return "SOURCE_MISSING"
    return "PARTIAL_SOURCE" if unresolved_events else "COMPLETE"


def calibration_quantile(residuals, min_samples=100):
    rank = math.ceil((len(residuals) + 1) * 0.8)
    if len(residuals) < min_samples or rank > len(residuals):
        return None
    return sorted(residuals)[rank - 1]


def crosses_origin(start, end, origin):
    return datetime.fromisoformat(start) < origin < datetime.fromisoformat(end)


def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def reserve_parse_rows(count):
    """Charge the complete batch before parsing; failed batches are not refunded."""
    path = OUT / "parse_budget.json"
    budget = json.loads(path.read_text()) if path.exists() else {"limit": 500000, "reserved_rows": 0}
    if count < 0 or budget["reserved_rows"] + count > budget["limit"]:
        raise LimitExceeded("cumulative parsed-row budget exceeded")
    budget["reserved_rows"] += count
    write_json("parse_budget.json", budget)


def digest(path, guard):
    sha = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(1024**2):
            guard()
            sha.update(chunk)
    return sha.hexdigest()


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "BikePortfolioStage0/1.0"})
    return urllib.request.urlopen(request, timeout=30)


def download_ranges(url, target, expected_size, budget, guard):
    """Reserve every requested range before sending it, including failed reads."""
    part = target.with_suffix(".part")
    # Never overwrite an earlier incomplete attempt without preserving evidence.
    if part.exists():
        raise ValueError("partial download already exists; inspect it before retrying")
    with part.open("xb") as dest:
        for start in range(0, expected_size, 8 * 1024**2):
            guard()
            end = min(start + 8 * 1024**2, expected_size) - 1
            requested = end - start + 1
            if budget["reserved_bytes"] + requested > budget["limit_bytes"]:
                raise LimitExceeded("cumulative source download budget exceeded")
            budget["reserved_bytes"] += requested
            write_json("source_budget.json", budget)
            request = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}",
                                                          "User-Agent": "BikePortfolioStage0/1.0"})
            with urllib.request.urlopen(request, timeout=30) as source:
                if source.status != 206 or source.headers.get("Content-Range") != f"bytes {start}-{end}/{expected_size}":
                    raise ValueError("server did not honor the bounded range")
                remaining = requested
                while remaining:
                    guard()
                    chunk = source.read1(min(65536, remaining))
                    if not chunk:
                        raise ValueError("incomplete range response")
                    if shutil.disk_usage(ROOT).free - len(chunk) < 10 * GIB:
                        raise LimitExceeded("pending write would breach disk reserve")
                    dest.write(chunk)
                    remaining -= len(chunk)
                    budget["received_bytes"] += len(chunk)
            write_json("source_budget.json", budget)
    if part.stat().st_size != expected_size:
        raise ValueError("archive size differs from listing")
    part.rename(target)


def inventory(guard):
    rows = []
    ns = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
    for year, month in [(y, m) for y in (2024, 2025, 2026) for m in range(1, 13)
                        if "202410" <= f"{y}{m:02}" <= "202609"]:
        guard()
        prefix = f"{year}{month:02}"
        row = {"source_month": f"{year}-{month:02}", "status": "NOT_VERIFIED",
               "integrity": "NOT_VERIFIED", "archive_url": "", "size_bytes": None}
        try:
            with get(f"{SOURCE}?list-type=2&prefix={prefix}&max-keys=50") as response:
                body = response.read(2 * 1024**2 + 1)
            if len(body) > 2 * 1024**2:
                raise LimitExceeded("metadata response too large")
            tree = ET.fromstring(body)
            objects = [(x.findtext("s:Key", namespaces=ns), x.findtext("s:Size", namespaces=ns))
                       for x in tree.findall("s:Contents", ns)]
            exact = [(key, size) for key, size in objects if key == f"{prefix}-citibike-tripdata.zip"]
            row.update(listed_objects=len(objects), listing_sha256=hashlib.sha256(body).hexdigest())
            if len(exact) == 1:
                key, size = exact[0]
                row.update(status="LISTED_NOT_DOWNLOADED", archive_url=f"{SOURCE}/{key}", size_bytes=int(size))
            else:
                row["status"] = "EXACT_MONTH_OBJECT_NOT_FOUND"
        except (OSError, ValueError, ET.ParseError) as exc:
            row["error_type"] = type(exc).__name__
        rows.append(row)
    return rows


def inspect_archive(path, month, row_budget, guard, start_fraction=0):
    """Hash every CSV member, but parse only a bounded sample of the first."""
    archive_sha = digest(path, guard)
    members, quality, stations, samples = [], Counter(), set(), []
    with zipfile.ZipFile(path) as archive:
        infos = [x for x in archive.infolist() if not x.is_dir() and x.filename.lower().endswith(".csv")
                 and not x.filename.startswith("__MACOSX/")]
        if not infos:
            raise ValueError("no CSV members")
        for info in archive.infolist():
            validate_member(info)
        if sum(x.file_size for x in infos) > 16 * GIB:
            raise LimitExceeded("archive total uncompressed size exceeds 16 GiB")
        for info in infos:
            sha = hashlib.sha256()
            with archive.open(info) as source:
                while chunk := source.read(1024**2):
                    guard()
                    sha.update(chunk)
            # Reading through EOF validates this member's CRC; no extraction.
            with archive.open(info) as source:
                header = next(csv.reader(io.TextIOWrapper(source, encoding="utf-8-sig")))
            members.append({"source_month": month, "zip_sha256": archive_sha,
                            "member_path": info.filename, "member_sha256": sha.hexdigest(),
                            "size_bytes": info.file_size, "compressed_bytes": info.compress_size,
                            "crc_status": "PASS", "header": header,
                            "schema_sha256": hashlib.sha256(json.dumps(header).encode()).hexdigest(),
                            "row_count_full": "NOT_VERIFIED"})
        info = infos[0]
        reserve_parse_rows(row_budget)
        with archive.open(info) as binary:
            header = members[0]["header"]
            if start_fraction:
                # Stream the skipped prefix in bounded chunks so deadlines remain checked.
                remaining = int(info.file_size * start_fraction)
                while remaining:
                    guard()
                    block = binary.read(min(1024**2, remaining))
                    if not block:
                        raise ValueError("sample offset beyond member end")
                    remaining -= len(block)
                binary.readline()  # Resume only at a full record boundary; raw format checked below.
            else:
                binary.readline()
            reader = csv.DictReader(io.TextIOWrapper(binary, encoding="utf-8-sig"), fieldnames=header)
            for row in itertools.islice(reader, row_budget):
                guard()
                quality["rows_parsed"] += 1
                if None in row or any(v is None for v in row.values()):
                    quality["malformed_sample_records"] += 1
                    continue
                for side in ("start", "end"):
                    station = row.get(f"{side}_station_id", "")
                    if station:
                        stations.add(station)
                    else:
                        quality[f"missing_{side}_station"] += 1
                for field in ("started_at", "ended_at"):
                    raw = row.get(field, "")
                    try:
                        value = datetime.fromisoformat(raw)
                        quality["offset_timestamps" if value.tzinfo else "naive_timestamps"] += 1
                        if (raw.startswith("2025-11-02 01:") or raw.startswith("2026-03-08 02:")):
                            quality[f"{field}_dst_sensitive"] += 1
                        quality[f"date_{raw[:10]}"] += 1
                    except ValueError:
                        quality[f"invalid_{field}"] += 1
                samples.append(row)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    estimated_output = sum(2 * sum(len(str(value).encode("utf-8")) for value in row.values()) + 256
                           for row in samples)
    if shutil.disk_usage(ROOT).free - estimated_output < 10 * GIB:
        raise LimitExceeded("sample output would breach disk reserve")
    with (PRIVATE / f"{month}-sample.csv").open("w", newline="", encoding="utf-8") as dest:
        writer = csv.DictWriter(dest, fieldnames=members[0]["header"])
        writer.writeheader()
        for row in samples:
            guard()
            writer.writerow(row)
    return members, {"source_month": month, "zip_sha256": archive_sha,
                     "zip_size_bytes": path.stat().st_size, "sample_member": info.filename,
                     "sample_start_fraction": start_fraction, "sample_not_random": True,
                     "distinct_station_ids_sample": len(stations), "quality_counts": dict(quality),
                     "timezone_semantics": "NOT_VERIFIED", "station_history": "NOT_VERIFIED",
                     "sample_sha256": digest(PRIVATE / f"{month}-sample.csv", guard)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Opt into bounded official source downloads")
    parser.add_argument("--max-download-bytes", type=int, default=2 * GIB)
    parser.add_argument("--max-rows", type=int, default=500000)
    parser.add_argument("--max-seconds", type=int, default=1800)
    args = parser.parse_args()
    if not (0 <= args.max_download_bytes <= 2 * GIB and 0 < args.max_rows <= 500000
            and 0 < args.max_seconds <= 1800):
        parser.error("limits may be lowered, not raised without owner approval")
    OUT.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    free_before = shutil.disk_usage(ROOT).free

    def deadline():
        # A stalled socket/decoder must not defeat the command wall-clock cap.
        try:
            write_json("deadline_exceeded.json", {"status": "BLOCKED", "max_seconds": args.max_seconds})
        finally:
            os._exit(124)

    watchdog = threading.Timer(args.max_seconds, deadline)
    watchdog.daemon = True
    watchdog.start()

    def guard():
        if time.monotonic() - started > args.max_seconds:
            raise LimitExceeded("runtime ceiling exceeded")
        if shutil.disk_usage(ROOT).free < 10 * GIB:
            raise LimitExceeded("free disk below 10 GiB reserve")

    months = inventory(guard)
    write_json("month_inventory.json", months)
    budget_path = OUT / "source_budget.json"
    budget = json.loads(budget_path.read_text()) if budget_path.exists() else {
        "reserved_bytes": 0, "received_bytes": 0, "limit_bytes": args.max_download_bytes}
    budget["limit_bytes"] = min(budget["limit_bytes"], args.max_download_bytes)
    downloaded_before = budget["received_bytes"]
    members, audits, errors = [], [], []
    selected = [x for x in months if x["source_month"] in {"2025-11", "2026-03"}]
    for entry in selected:
        if not args.download or not entry["archive_url"]:
            continue
        target = PRIVATE / entry["archive_url"].rsplit("/", 1)[-1]
        try:
            guard()
            if not target.exists():
                if entry["size_bytes"] > budget["limit_bytes"] - budget["reserved_bytes"]:
                    raise LimitExceeded("archive would exceed total source budget")
                download_ranges(entry["archive_url"], target, entry["size_bytes"], budget, guard)
            result, audit = inspect_archive(target, entry["source_month"], args.max_rows // 2, guard,
                                            0.22 if entry["source_month"] == "2026-03" else 0)
            members.extend(result)
            audits.append(audit)
            entry.update(integrity="MEMBER_CRC_SHA256_VERIFIED", status="CONFIRMED_BYTES",
                         zip_sha256=audit["zip_sha256"])
            write_json("source_sample_audit.json", audits)
            print(json.dumps({"month": entry["source_month"], "members": len(result),
                              "parsed": audit["quality_counts"]["rows_parsed"]}), flush=True)
        except (OSError, ValueError, zipfile.BadZipFile, LimitExceeded) as exc:
            errors.append({"month": entry["source_month"], "type": type(exc).__name__, "reason": str(exc)})
            break
    write_json("month_inventory.json", months)
    (OUT / "zip_member_manifest.jsonl").write_text(
        "".join(json.dumps(x, sort_keys=True) + "\n" for x in members), encoding="utf-8")
    write_json("source_sample_audit.json", audits)
    write_json("source_run.json", {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(), "runtime_seconds": time.monotonic() - started,
        "source_download_bytes_this_run": budget["received_bytes"] - downloaded_before,
        "source_reserved_bytes_cumulative": budget["reserved_bytes"], "max_download_bytes": args.max_download_bytes,
        "max_parsed_rows": args.max_rows, "parsed_rows": sum(x["quality_counts"]["rows_parsed"] for x in audits),
        "max_seconds": args.max_seconds, "free_bytes_before": free_before,
        "free_bytes_after": shutil.disk_usage(ROOT).free, "errors": errors,
        "environment": {"platform": platform.platform(), "python": platform.python_version()},
        "semantics": "Source timestamp timezone and complete-month row counts NOT_VERIFIED"})
    watchdog.cancel()
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
