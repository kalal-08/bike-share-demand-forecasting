"""One verification-only recovery; failed inputs remain immutable and never get reparsed."""

import ast
import hashlib
import importlib.metadata
import inspect
import json
import math
import sqlite3
import time
from dataclasses import asdict
from pathlib import Path

from scripts.stage0_audit import digest, utc_candidates
from scripts.stage0_followup import timestamp_endpoint
from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.contracts.archive import checked_hash
from src.v2.contracts.trip import CanonicalTrip
from src.v2.data.archive import audit_archive
from src.v2.data.canonical import canonicalize
from src.v2.data import ingest as pipeline


def verify_recipe(spec, authority, failed_state, guard):
    """Bind recovery to the executed recipe, not the corrected verifier's file hash."""
    original = Path(authority["executed_ingest_path"])
    hashes = authority["executed_code_hashes"]
    if digest(original, guard) != hashes.get("src/v2/data/ingest.py"):
        raise ValueError("executed ingestion backup hash differs from authorization")
    current = pipeline.code_hashes()
    for name, value in current.items():
        if name != "src/v2/data/ingest.py" and value != hashes.get(name):
            raise ValueError("transformation dependency differs from executed recipe")
    def generating_code(text):
        tree = ast.parse(text)
        tree.body = [n for n in tree.body if not isinstance(n, ast.FunctionDef)
                     or n.name not in {"_verify_manifest", "check_provenance"}]
        return ast.dump(tree, include_attributes=False)
    if generating_code(original.read_text()) != generating_code(Path(pipeline.__file__).read_text()):
        raise ValueError("generating implementation changed; verification-only recovery refused")
    inputs = {"archives": [{"source_month": spec.source_month, "sha256": spec.sha256,
                            "members": [asdict(m) for m in spec.members]}],
              "policies": pipeline.POLICIES,
              "parser_code": {name: hashes[name] for name in current},
              "timestamp_code": hashlib.sha256((inspect.getsource(timestamp_endpoint)
                                                 + inspect.getsource(utc_candidates)).encode()).hexdigest(),
              "tzdata_version": importlib.metadata.version("tzdata")}
    key = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    if key != failed_state.get("data_snapshot_hash"):
        raise ValueError("failed snapshot does not match authenticated transformation recipe")
    return key


def reference_index(path, output, members, guard):
    """Export the accepted Stage 0 fingerprint index without modifying its SQLite file."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    offsets, expected, total = {}, {}, 0
    for member in members:
        offsets[member["member"]] = total
        expected[member["member"]] = member["parsed_rows"]
        total += member["parsed_rows"]
    schema = pa.schema([("record_index", pa.int64()), ("ride", pa.string()),
                        ("fingerprint", pa.binary(32)), ("member", pa.string()), ("row_number", pa.int64())])
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    count = 0
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA cache_size=-32768")
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("reference ledger integrity failure")
        cursor = db.execute("SELECT ride,fingerprint,member,row_number FROM rides")
        with pq.ParquetWriter(output, schema, compression="zstd") as writer:
            while rows := cursor.fetchmany(10000):
                guard()
                batch = []
                for ride, fingerprint, member, ordinal in rows:
                    if (member not in offsets or type(ordinal) is not int
                            or not 1 <= ordinal <= expected[member]
                            or not isinstance(ride, str) or not ride.strip()):
                        raise ValueError("invalid reference member/ordinal/ride provenance")
                    batch.append({"record_index": offsets[member] + ordinal, "ride": ride,
                                  "fingerprint": fingerprint, "member": member, "row_number": ordinal})
                writer.write_table(pa.Table.from_pylist(batch, schema=schema))
                count += len(batch)
                if count > total:
                    raise ValueError("reference ledger has unexpected additional records")
        if count != total:
            raise ValueError("reference ledger row count differs from accepted member receipt")
        return count
    finally:
        db.close()


def verify_retained(spec, failed, reference, authority, work, guard):
    """Check every saved raw fingerprint, original transformation and output value."""
    import pyarrow.parquet as pq

    sources = sorted((failed / "staging").glob("source-*.parquet"))
    if len(sources) != 1:
        raise ValueError("recovery requires exactly one retained April source partition")
    expected = {m.name: m for m in spec.members}
    members = authority["reference_members"]
    if ({m["member"] for m in members} != set(expected)
            or len(members) != len(expected)
            or any(m["sha256"] != expected[m["member"]].sha256 for m in members)):
        raise ValueError("reference source hashes differ from registered archive")
    total = reference_index(reference, work / "reference.parquet", members, guard)
    if total != authority["reference_rows"]:
        raise ValueError("reference population differs from approved source evidence")
    transformed = 0
    for batch in pq.ParquetFile(sources[0]).iter_batches(batch_size=1000):
        guard()
        for record in batch.to_pylist():
            transformed += 1
            if record["record_index"] != transformed or record["source_member"] not in expected:
                raise ValueError("retained source ordinal population is inconsistent")
            member = expected[record["source_member"]]
            raw = json.loads(record["raw_record_json"])
            wanted = vars(canonicalize(raw, spec.source_month, spec.sha256, member.name,
                                       member.sha256, record["source_row_number"]))
            if any(record[name] != value for name, value in wanted.items()):
                raise ValueError("retained transformation differs from the executed canonical recipe")
        if transformed % 100000 == 0:
            print(f"Recovery transformed_rows_verified={transformed:,}", flush=True)
    if transformed != total:
        raise ValueError("retained source count differs from accepted reference population")
    db = pipeline.connection(work)
    try:
        db.read_parquet(str(sources[0]), hive_partitioning=False).create_view("s")
        db.read_parquet(str(work / "reference.parquet")).create_view("r")
        accepted = failed / "accepted"
        db.read_parquet([str(p) for p in accepted.glob("source_month=*/canonical.parquet")]
                        + [str(accepted / "quarantine.parquet")], hive_partitioning=False).create_view("t")
        db.read_parquet(str(accepted / "occurrences.parquet"), hive_partitioning=False).create_view("o")
        db.read_parquet(str(accepted / "quality.parquet"), hive_partitioning=False).create_view("q")
        if db.execute("SELECT count(*),count(DISTINCT record_index),min(record_index),max(record_index) FROM r").fetchone() != (total, total, 1, total):
            raise ValueError("reference row provenance is not a unique complete population")
        fields = list(CanonicalTrip.__dataclass_fields__)
        retained = " OR ".join(f"x.{name} IS DISTINCT FROM s.{name}" for name in fields)
        occurrence = " OR ".join(f"x.{name} IS DISTINCT FROM s.{name}" for name in
                                  ("source_month", "source_manifest_id", "source_member", "source_member_sha256",
                                   "source_row_number", "ride_id_raw", "content_sha256"))
        for lower in range(1, total + 1, 100000):
            guard()
            upper = min(total, lower + 99999)
            join = f"FROM (SELECT * FROM s WHERE record_index BETWEEN {lower} AND {upper}) s LEFT JOIN (SELECT * FROM r WHERE record_index BETWEEN {lower} AND {upper}) r USING(record_index)"
            if db.execute("SELECT count(*) " + join + " WHERE r.record_index IS NULL OR r.ride IS DISTINCT FROM s.ride_id_raw OR r.member IS DISTINCT FROM s.source_member OR r.row_number IS DISTINCT FROM s.source_row_number").fetchone()[0]:
                raise ValueError("retained source identity/provenance differs from accepted Stage 0 records")
            cursor = db.execute("SELECT s.raw_record_json,r.fingerprint " + join + " WHERE r.fingerprint IS DISTINCT FROM from_hex(s.content_sha256)")
            while rows := cursor.fetchmany(1000):
                guard()
                for raw, fingerprint in rows:
                    # Stage 0 escaped non-ASCII text; Stage 1 deliberately retained Unicode.
                    normalized = json.dumps(json.loads(raw), sort_keys=True, separators=(",", ":"))
                    if hashlib.sha256(normalized.encode()).digest() != fingerprint:
                        raise ValueError("raw content fingerprint differs from accepted source reference")
            for view, expression in (("t", retained), ("o", occurrence)):
                bad = db.execute(f"SELECT count(*) FROM (SELECT * FROM {view} WHERE record_index BETWEEN ? AND ?) x LEFT JOIN (SELECT * FROM s WHERE record_index BETWEEN ? AND ?) s USING(record_index) WHERE s.record_index IS NULL OR {expression} OR x.row_outcome IS DISTINCT FROM s.row_status OR x.duplicate_of IS DISTINCT FROM s.record_index", [lower, upper, lower, upper]).fetchone()[0]
                if bad:
                    raise ValueError("retained output values differ from authenticated source transformations")
            for side, direction, time_field, candidate in (("start", "departures", "started_at", "departure"), ("end", "arrivals", "ended_at", "arrival")):
                mapping = {name: name for name in ("source_month", "source_manifest_id", "source_member", "source_member_sha256", "source_row_number", "reason_codes")}
                mapping.update(raw_station_id=side+"_station_raw", identity_status=side+"_identity_status", raw_timestamp=time_field+"_raw", instant_utc=time_field+"_utc", time_status=side+"_time_status", candidates_utc=side+"_candidates_utc", raw_id_time_candidate=candidate+"_candidate", row_outcome="row_status")
                different = " OR ".join(f"x.{name} IS DISTINCT FROM s.{field}" for name, field in mapping.items())
                bad = db.execute(f"SELECT count(*) FROM (SELECT * FROM q WHERE direction=? AND record_index BETWEEN ? AND ?) x LEFT JOIN (SELECT * FROM s WHERE record_index BETWEEN ? AND ?) s USING(record_index) WHERE s.record_index IS NULL OR {different}", [direction, lower, upper, lower, upper]).fetchone()[0]
                if bad:
                    raise ValueError("quality values differ from authenticated directional transformations")
        grouped = db.execute("SELECT source_member,count(*),min(source_row_number),max(source_row_number) FROM s GROUP BY 1").fetchall()
        if sorted(grouped) != sorted((m["member"],m["parsed_rows"],1,m["parsed_rows"]) for m in members):
            raise ValueError("retained member row counts do not reconcile")
        outcomes = dict(db.execute("SELECT row_outcome,count(*) FROM o GROUP BY 1").fetchall())
        if sum(outcomes.values()) != total:
            raise ValueError("retained occurrence population does not reconcile")
        logical = hashlib.sha256()
        cursor = db.execute("SELECT source_manifest_id,source_member,source_row_number,content_sha256,row_outcome FROM o ORDER BY record_index")
        while rows := cursor.fetchmany(1000):
            guard()
            for row in rows:
                logical.update((json.dumps(row, separators=(",", ":")) + "\n").encode())
        return {"parsed_rows": total, "row_outcomes": outcomes, "canonical_rows": outcomes.get("CANONICAL", 0),
                "reference_rows_verified": total, "transformed_rows_verified": transformed,
                "logical_content_sha256": logical.hexdigest(), "members": members}
    finally:
        db.close()


def verify_candidate_cache(workspace, guard, receipt_name="accounting.json"):
    """Read the durable candidate afresh without making it publicly authoritative."""
    guard()
    if receipt_name not in {"accounting.json","acceptance_accounting.json"}:
        raise ValueError("unsupported cache accounting record")
    state = json.loads((workspace / receipt_name).read_text())
    path = workspace / "candidate_manifest.json"
    if (state.get("status") != "PENDING_CACHE_CHECK"
            or digest(path, guard) != state.get("candidate_manifest_sha256")):
        raise ValueError("uncommitted cache candidate is not authenticated")
    manifest = json.loads(path.read_text())
    if manifest["data_snapshot_hash"] != state.get("data_snapshot_hash"):
        raise ValueError("cache candidate snapshot differs from recovery accounting")
    result = pipeline._verify_manifest(workspace, manifest, guard)
    return dict(result, cache_hit=True, source_rows_parsed_this_operation=0,
                cache_scope="VERIFIED_UNPUBLISHED_SNAPSHOT")


def recover(spec, failed, workspace, reference, authority, limits):
    """Recover once into a new immutable namespace; no raw-source parsing or rebuilding."""
    import psutil

    reference_pin = checked_hash(authority.get("reference_ledger_sha256"))
    started = time.monotonic() - 2
    failed, workspace, reference = Path(failed), Path(workspace), Path(reference)
    workspace.mkdir(exist_ok=False)
    state_path = workspace / "accounting.json"
    state = {"status": "ACTIVE_VERIFICATION_NO_RETRY", "source_csv_rows_parsed": 0}
    guard = None
    prior = 0
    try:
        if psutil.virtual_memory().available < limits.min_available_start:
            raise RuntimeError("available RAM below recovery preflight reserve")
        old = json.loads((failed / "accounting.json").read_text())
        if (not isinstance(old, dict) or type(old.get("elapsed_seconds")) not in (int, float)
                or not math.isfinite(old["elapsed_seconds"]) or old["elapsed_seconds"] < 0
                or type(old.get("reserved_rows")) is not int or old["reserved_rows"] < 0
                or not isinstance(old.get("limits"), dict)):
            raise ValueError("invalid failed accounting; no recovery or accounting reset permitted")
        prior = old["elapsed_seconds"] + authority["prior_audit_seconds"]
        if (old.get("status") != "FAILED_NO_RETRY" or old["limits"] != asdict(limits)
                or (failed / "writer.lock").exists() or (failed / "accepted/manifest.json").exists()
                or old["reserved_rows"] > limits.max_rows or prior >= limits.max_seconds):
            raise ValueError("failed source accounting is not admissible for the approved recovery")
        guard = ResourceGuard(workspace.parent, max_seconds=limits.max_seconds-prior,
                              max_rss=limits.max_rss, max_disk=limits.max_disk, min_free=limits.min_free,
                              min_available_ram=limits.min_available_runtime)
        guard.started = started
        guard.start()
        state.update(reserved_rows=old["reserved_rows"], elapsed_seconds=prior, limits=asdict(limits),
                     operations=[], failed_accounting_sha256=authority["failed_accounting_sha256"],
                     interrupted_processing_upper_bound_seconds=limits.max_seconds)
        save_json(state_path, state)
        if digest(failed / "accounting.json", guard.check) != authority["failed_accounting_sha256"]:
            raise ValueError("failed receipt hash changed; do not reset or infer accounting")
        key = verify_recipe(spec, authority, old, guard.check)
        audit_archive(spec, limits, guard.check)
        protected = [p for p in failed.rglob("*") if p.is_file()] + [reference]
        hashes = {str(p): digest(p, guard.check) for p in protected}
        if hashes[str(reference)] != reference_pin:
            raise ValueError("reference ledger differs from its acceptance-time hash")
        print("Recovery source/recipe/retained-file hashes verified; checking every saved row", flush=True)
        metrics = verify_retained(spec, failed, reference, authority, workspace, guard.check)
        accepted = workspace / "accepted"
        accepted.mkdir()
        files = []
        for source in sorted((failed / "accepted").rglob("*.parquet")):
            path = accepted / source.relative_to(failed / "accepted")
            path.parent.mkdir(parents=True, exist_ok=True)
            with source.open("rb") as incoming, path.open("xb") as outgoing:
                while block := incoming.read(1024**2):
                    guard.check()
                    outgoing.write(block)
            value = digest(path, guard.check)
            if value != hashes[str(source)]:
                raise ValueError("recovery copy changed candidate output bytes")
            files.append({"path": path.relative_to(accepted).as_posix(), "bytes": path.stat().st_size, "sha256": value})
        manifest = dict(metrics, status="INITIAL_BATCH_PASS", run_id=workspace.name, data_snapshot_hash=key,
                        parser_code_hashes=authority["executed_code_hashes"], files=files,
                        recovered_from_failed_run=failed.name, source_snapshot_complete=True,
                        source_rows_parsed_this_operation=0, production_eligible_endpoints=0,
                        not_production_target_data=True, historical_station_validity="NOT_VERIFIED",
                        calendar_window_complete="NOT_VERIFIED", provider_timezone_verified=False,
                        timestamp_policy_basis="OWNER_APPROVED_PROVISIONAL", policies=pipeline.POLICIES,
                        sources=[{"source_month": spec.source_month, "zip_sha256": spec.sha256,
                                  "zip_bytes": spec.path.stat().st_size, "source_url": spec.source_url}],
                        verification_code_sha256={"recovery": digest(Path(__file__), guard.check),
                                                  "ingest_verifier": digest(Path(pipeline.__file__), guard.check)})
        from src.v2.data.verification import checkpoint_outputs
        state['output_descriptor_sha256'] = checkpoint_outputs(workspace,manifest,guard.check)
        save_json(state_path,state)
        manifest["verification"] = pipeline._verify_manifest(workspace, manifest, guard.check)
        for name, value in hashes.items():
            if digest(Path(name), guard.check) != value:
                raise ValueError("original failed/source-reference evidence changed during recovery")
        save_json(workspace / "candidate_manifest.json", manifest)
        state.update(status="PENDING_CACHE_CHECK", data_snapshot_hash=key,
                     candidate_manifest_sha256=digest(workspace / "candidate_manifest.json", guard.check),
                     elapsed_seconds=prior+guard.measurements()["runtime_seconds"])
        save_json(state_path, state)
        # An abrupt stop during cache checking must leave no accepted manifest or COMPLETE receipt.
        cache = verify_candidate_cache(workspace, guard.check)
        guard.check()
        save_json(accepted / "manifest.json", manifest)
        state.update(status="COMPLETE", cache_reuse_verified=True,
                     accepted_manifest_sha256=digest(accepted / "manifest.json", guard.check),
                     elapsed_seconds=prior+guard.measurements()["runtime_seconds"],
                     operations=[{"operation": "verification_only_recovery", "source_rows_parsed": 0},
                                 {"operation": "authenticated_cache_reuse", "source_rows_parsed": 0}])
        save_json(state_path, state)
        return dict(metrics, status="RECOVERED_INITIAL_BATCH_PASS", quality_rows=cache["quality_rows"],
                    source_csv_rows_parsed=0, reserved_rows=state["reserved_rows"], cache_reuse=cache,
                    resources=guard.measurements(), accounting=state, original_files_sha256=hashes,
                    manifest_sha256=state["accepted_manifest_sha256"])
    except BaseException as exc:
        state.update(status="FAILED_NO_RETRY", error=type(exc).__name__+": "+str(exc))
        if guard:
            state["elapsed_seconds"] = prior+guard.measurements()["runtime_seconds"]
        save_json(state_path, state)
        raise
    finally:
        if guard:
            guard.stop()
