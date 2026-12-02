"""Explicitly scoped local Stage 1 commands. No download or database-serving path."""

import argparse
import csv
import hashlib
import json
import sqlite3
import sys
import zipfile
from dataclasses import asdict
from pathlib import Path

from duckdb import Error as DuckDBError

from scripts.stage0_snapshot import save_json
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data.ingest import ingest


ROOT = Path(__file__).resolve().parents[2]


def load_registry(path, months):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    if config.get("authorization") != "STAGE1_CACHED_APRIL_INITIAL_V1" or months != ["2026-04"]:
        raise ValueError("only the initial cached-April batch is authorized")
    if len(config["archives"]) != 1:
        raise ValueError("exactly one cached archive is authorized")
    spec_dict = dict(config["archives"][0])
    path = (ROOT / spec_dict["path"]).resolve()
    if (path != (ROOT / "data/raw/202604-citibike-tripdata.zip").resolve()
            or not path.is_relative_to(ROOT.resolve()) or not path.is_relative_to((ROOT / "data/raw").resolve())):
        raise ValueError("source path is outside the authorized cached file")
    spec_dict["path"] = str(path)
    spec = ArchiveSpec.from_dict(spec_dict)
    if spec.source_month != "2026-04":
        raise ValueError("source month is not authorized")
    pinned = [json.loads(line) for line in (ROOT / "artifacts/v2/stage0/zip_member_manifest.jsonl").read_text().splitlines()]
    expected = {m["member_path"]: m for m in pinned}
    if len(pinned) != 4 or len(spec.members) != 4 or len(expected) != 4:
        raise ValueError("the approved archive requires four distinct pinned members")
    if {m.name for m in spec.members} != set(expected):
        raise ValueError("member registry differs from approved source evidence")
    for member in spec.members:
        evidence = expected[member.name]
        if (spec.sha256 != evidence["zip_sha256"] or member.sha256 != evidence["member_sha256"]
                or member.size_bytes != evidence["size_bytes"] or list(member.header) != evidence["header"]):
            raise ValueError("registry hash/metadata differs from approved Stage 0 evidence")
    limits = Limits(**config["limits"])
    approved = Limits()
    for key, value in asdict(limits).items():
        if key.startswith("min_"):
            if value < getattr(approved, key):
                raise ValueError("resource reserve cannot be weakened")
        elif value > getattr(approved, key):
            raise ValueError("resource ceiling cannot exceed initial authorization")
    work = (ROOT / config["workspace"]).resolve()
    if work != (ROOT / "data/v2/stage1/april_initial").resolve() or not work.is_relative_to(ROOT.resolve()):
        raise ValueError("workspace must be the authorized immutable initial namespace")
    return [spec], work, limits


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("source-audit", "ingest", "verify-ingest", "recover-ingest"):
        command = sub.add_parser(name)
        command.add_argument("--config", default="configs/v2/sources.json")
        command.add_argument("--months", nargs="+", default=["2026-04"])
        command.add_argument("--run-id", default="april_initial", choices=["april_initial"])
        command.add_argument("--report", help="New source-safe evidence JSON under artifacts/v2/ingest")
        if name == "recover-ingest":
            command.add_argument("--execute-approved-april-recovery", action="store_true")
        if name == "verify-ingest":
            command.add_argument("--manifest", help="Read-only logical collection receipt verification")
            command.add_argument("--manifest-sha256")
            command.add_argument("--evidence", help="Existing accepted batch validation JSON")
            command.add_argument("--evidence-sha256")
    args = parser.parse_args(argv)
    try:
        if args.command == "verify-ingest" and args.manifest:
            from src.v2.data.admission import verify_receipts

            supplied = list(argv) if argv is not None else sys.argv[1:]
            if any(a.split('=')[0] in {'--config', '--months', '--run-id', '--report'} for a in supplied):
                raise ValueError('collection receipt mode cannot mix legacy ingestion options')
            try:
                result = verify_receipts(args.manifest, args.manifest_sha256,
                    args.evidence, args.evidence_sha256, ROOT)
            except (KeyError, TypeError) as exc:
                raise ValueError('malformed collection receipt') from exc
            print(json.dumps(result, indent=2))
            return 0
        if args.command == "verify-ingest" and any((args.manifest_sha256, args.evidence, args.evidence_sha256)):
            raise ValueError('collection proof options require --manifest')
        if args.command == "recover-ingest" and not args.execute_approved_april_recovery:
            raise ValueError("verification-only recovery requires explicit approved opt-in")
        specs, work, limits = load_registry(args.config, args.months)
        report = None
        if args.report:
            report = (ROOT / args.report).resolve()
            if (not report.is_relative_to((ROOT / "artifacts/v2/ingest").resolve()) or not report.is_relative_to(ROOT.resolve())
                    or report.suffix != ".json" or report.exists()):
                raise ValueError("report must be a new JSON in the Stage 1 evidence directory")
            report.parent.mkdir(parents=True, exist_ok=True)
        if args.command == "recover-ingest":
            from src.v2.data.recovery import recover

            authority = json.loads((ROOT / "artifacts/v2/ingest/recovery_authorization.json").read_text())
            if authority.get("scope") != "STAGE1_APRIL_VERIFICATION_RECOVERY_V1" or not authority.get("owner_approved"):
                raise ValueError("no approved April verification-only recovery grant")
            for name, value in authority["execution_code_hashes"].items():
                if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != value:
                    raise ValueError("recovery execution code differs from approved receipt")
            reference_report = ROOT / "artifacts/v2/stage0/snapshot_memory_recovery_verification.json"
            if hashlib.sha256(reference_report.read_bytes()).hexdigest() != authority["reference_report_sha256"]:
                raise ValueError("accepted source-reference receipt hash changed")
            source = json.loads(reference_report.read_text())
            if (source["zip_sha256"] != specs[0].sha256 or not source["source_snapshot_complete"]
                    or source["unique_rows"] != authority["reference_rows"]
                    or any(source[key] for key in ("exact_duplicates", "conflicting_duplicates", "missing_ride_ids", "malformed_rows"))
                    or source["members"] != authority["reference_members"]):
                raise ValueError("reference source population is not the approved unique April snapshot")
            authority["executed_ingest_path"] = str(ROOT / authority["executed_ingest_path"])
            reference = ROOT / source["private_evidence"] / "ledger.sqlite"
            result = recover(specs[0], work, ROOT / "data/v2/stage1/april_recovery_1",
                             reference, authority, limits)
        else:
            result = ingest(specs, work, limits, operation=args.command)
        if report:
            save_json(report, result)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, RuntimeError, csv.Error, zipfile.BadZipFile, DuckDBError, sqlite3.Error) as exc:
        print(json.dumps({"error": type(exc).__name__, "reason": str(exc), "operation": args.command}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
