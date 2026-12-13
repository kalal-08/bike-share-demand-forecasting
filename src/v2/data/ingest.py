"""One bounded local ingestion, immutable publication, and zero-reparse verification."""

import hashlib
import importlib.metadata
import inspect
import json
import math
import os
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.stage0_audit import LimitExceeded, digest, utc_candidates
from scripts.stage0_followup import POLICY_BASIS, TARGET_DEFINITION, TIMESTAMP_POLICY, timestamp_endpoint
from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.contracts.archive import Limits
from src.v2.contracts.trip import RowStatus, arrow_schema
from src.v2.data.archive import audit_archive
from src.v2.data.canonical import canonicalize
from src.v2.data.zipstream import stream_archive


POLICIES = {"schema_version": "CANONICAL_TRIP_V1", "parser_version": "STAGE1_PARSER_V1",
            "timezone_policy_version": TIMESTAMP_POLICY, "quality_policy_version": "RAW_ENDPOINT_QUALITY_V1"}
KINDS = {status.value for status in RowStatus}


@contextmanager
def timed_operation(work,name):
    """Persist phase cost on success or failure; parsing is only one part of the budget."""
    path=Path(work)/'operation_timings.json'
    state=json.loads(path.read_text()) if path.exists() else {'operations':[]}
    entry={'operation':name,'started_monotonic':time.monotonic(),'status':'ACTIVE'}
    state['operations'].append(entry)
    save_json(path,state)
    try:
        yield
        entry['status']='PASS'
    except BaseException:
        entry['status']='FAILED'
        raise
    finally:
        entry['seconds']=time.monotonic()-entry['started_monotonic']
        save_json(path,state)
        print(f'Operation {name}: {entry["seconds"]:.3f}s {entry["status"]}',flush=True)


def code_hashes():
    files = [Path(__file__), Path(inspect.getfile(canonicalize)),
             Path(inspect.getfile(arrow_schema)), Path(inspect.getfile(stream_archive)),
             Path(inspect.getfile(audit_archive)), Path(__file__).with_name("reconcile.py")]
    return {str(p.relative_to(Path(__file__).resolve().parents[3])).replace("\\", "/"):
            hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def snapshot_key(specs, policies=None):
    effective = dict(POLICIES, **{k: v for k, v in (policies or {}).items() if k in POLICIES})
    inputs = {"archives": [{"source_month": s.source_month, "sha256": s.sha256,
                            "members": [asdict(m) for m in s.members]} for s in specs],
              "policies": effective, "parser_code": code_hashes(),
              "timestamp_code": hashlib.sha256((inspect.getsource(timestamp_endpoint)
                                                 + inspect.getsource(utc_candidates)).encode()).hexdigest(),
              "tzdata_version": importlib.metadata.version("tzdata")}
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def connection(work):
    import duckdb

    db = duckdb.connect(config={"threads": 1, "memory_limit": "512MB",
                               "autoinstall_known_extensions": False, "autoload_known_extensions": False})
    # TIMESTAMPTZ truncation follows the session zone; host half-hour offsets must not shift UTC buckets.
    db.execute("SET TimeZone='UTC'")
    db.execute("SET temp_directory = ?", [str(work / "duckdb_tmp")])
    db.execute("SET max_temp_directory_size = '1GB'")
    return db


def sql_literal(value):
    return "'" + str(value).replace("'", "''") + "'"


def write_query(db, query, path, guard):
    path.parent.mkdir(parents=True, exist_ok=True)
    guard()
    db.execute(f"COPY ({query}) TO {sql_literal(path)} (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 65536)")
    guard()


def finalize(staging_files, identities, accepted, guard):
    """Reconcile every occurrence before exporting; late conflicts invalidate earlier candidates."""
    db = connection(accepted.parent)
    try:
        db.read_parquet([str(p) for p in staging_files], hive_partitioning=False).create_view("staged")
        db.read_parquet(str(identities), hive_partitioning=False).create_view("identities")
        db.execute("""CREATE VIEW reconciled AS SELECT s.*, i.first_row AS duplicate_of,
          CASE WHEN s.ride_id_dedup_key IS NULL THEN 'MISSING_RIDE_ID'
               WHEN i.conflict=1 THEN 'CONFLICTING_RIDE_ID'
               WHEN s.record_index<>i.first_row THEN 'EXACT_DUPLICATE'
               ELSE s.row_status END AS row_outcome
          FROM staged s LEFT JOIN identities i ON s.ride_id_dedup_key=i.ride_id""")
        outcomes = dict(db.execute("SELECT row_outcome,count(*) FROM reconciled GROUP BY 1").fetchall())
        if not set(outcomes) <= KINDS:
            raise ValueError("unclassified source records")
        parsed = sum(outcomes.values())
        conflicting_ids = db.execute("SELECT count(*) FROM identities WHERE conflict=1").fetchone()[0]
        overlap = 0
        if conflicting_ids:
            overlap = db.execute("""SELECT coalesce(sum(n-1),0) FROM (
                SELECT count(*) AS n FROM reconciled WHERE row_outcome='CONFLICTING_RIDE_ID'
                GROUP BY ride_id_dedup_key,content_sha256)""").fetchone()[0]
        months = [r[0] for r in db.execute("SELECT DISTINCT source_month FROM reconciled ORDER BY 1").fetchall()]
        for month in months:
            write_query(db, f"SELECT * FROM reconciled WHERE row_outcome='CANONICAL' AND source_month={sql_literal(month)}",
                        accepted / f"source_month={month}" / "canonical.parquet", guard)
        write_query(db, "SELECT * FROM reconciled WHERE row_outcome NOT IN ('CANONICAL','EXACT_DUPLICATE')",
                    accepted / "quarantine.parquet", guard)
        write_query(db, """SELECT record_index,source_month,source_manifest_id,source_member,
                    source_member_sha256,source_row_number,ride_id_raw,content_sha256,
                    row_outcome,duplicate_of FROM reconciled""", accepted / "occurrences.parquet", guard)
        endpoint_queries = []
        for side, direction, time_field, candidate in (("start", "departures", "started_at", "departure"),
                                                        ("end", "arrivals", "ended_at", "arrival")):
            endpoint_queries.append(f"""SELECT record_index,source_month,source_manifest_id,source_member,
                source_member_sha256,source_row_number,row_outcome,{sql_literal(direction)} AS direction,
                {side}_station_raw AS raw_station_id,{side}_identity_status AS identity_status,
                {time_field}_raw AS raw_timestamp,{time_field}_utc AS instant_utc,
                {side}_time_status AS time_status,{side}_candidates_utc AS candidates_utc,
                date_trunc('hour',{time_field}_utc) AS time_bucket_utc,
                {candidate}_candidate AS raw_id_time_candidate,
                NULL::BOOLEAN AS production_eligible,FALSE AS replay_eligible,reason_codes
                FROM reconciled""")
        # This ledger describes raw identity/time quality, not target-specific accepted counts.
        write_query(db, " UNION ALL ".join(endpoint_queries), accepted / "quality.parquet", guard)
        db.read_parquet(str(accepted / "quality.parquet")).create_view("quality")
        endpoint_summary = [dict(zip(("direction", "identity_status", "endpoints"), row)) for row in
                            db.execute("SELECT direction,identity_status,count(*) FROM quality GROUP BY 1,2 ORDER BY 1,2").fetchall()]
        for entry in endpoint_summary:
            entry.update(denominator=parsed, rate=entry["endpoints"] / parsed if parsed else None)
        temporal_summary = [dict(zip(("direction", "time_status", "endpoints"), row)) for row in
                            db.execute("SELECT direction,time_status,count(*) FROM quality GROUP BY 1,2 ORDER BY 1,2").fetchall()]
        quality_by_outcome = [dict(zip(("direction", "row_outcome", "endpoints", "raw_candidates"), row)) for row in
                             db.execute("SELECT direction,row_outcome,count(*),sum(raw_id_time_candidate::INTEGER) FROM quality GROUP BY 1,2 ORDER BY 1,2").fetchall()]
        partition_observations = [dict(zip(("direction", "source_month", "source_text_month", "endpoints"), row)) for row in
                                  db.execute("SELECT direction,source_month,substr(raw_timestamp,1,7),count(*) FROM quality GROUP BY 1,2,3 ORDER BY 1,2,3").fetchall()]
        logical = hashlib.sha256()
        cursor = db.execute("SELECT source_manifest_id,source_member,source_row_number,content_sha256,row_outcome FROM reconciled ORDER BY record_index")
        while rows := cursor.fetchmany(1000):
            guard()
            for row in rows:
                logical.update((json.dumps(row, separators=(",", ":")) + "\n").encode())
        return {"parsed_rows": parsed, "row_outcomes": outcomes,
                "duplicate_intersections": {"conflicting_ride_ids": conflicting_ids,
                                            "exact_content_duplicates_inside_conflicts": overlap,
                                            "note": "overlapping diagnostic, not an additional mutually exclusive row outcome"},
                "canonical_rows": outcomes.get("CANONICAL", 0),
                "endpoint_summary": endpoint_summary, "timestamp_summary": temporal_summary,
                "endpoint_by_row_outcome": quality_by_outcome,
                "partition_observations": partition_observations,
                "logical_content_sha256": logical.hexdigest(), "production_eligible_endpoints": 0,
                "endpoint_denominator": "all parsed source occurrences, including duplicates and quarantines; see outcome breakdown"}
    finally:
        db.close()


def accounting_file(work, guard):
    """A verification addendum may anchor acceptance without rewriting a failed receipt."""
    work = Path(work)
    original = work/"accounting.json"
    addendum = work/"acceptance_accounting.json"
    if addendum.exists():
        old = json.loads(original.read_text())
        new = json.loads(addendum.read_text())
        expected_reserved=old.get('reserved_rows')
        if new.get('comparison_accounting_path'):
            comparison=Path(new['comparison_accounting_path']).resolve()
            if comparison.parent!=(work/'comparison').resolve():
                raise ValueError('comparison accounting path is outside its namespace')
            debt=json.loads(comparison.read_text())
            additional=debt.get('additional_reserved_rows')
            if (type(additional) is not int or additional<0
                or additional>debt['comparison_row_cap']
                or debt['prior_reserved_rows']!=old['reserved_rows']
                or debt['original_failed_accounting_sha256']!=digest(original,guard)
                or debt['cumulative_reserved_rows']!=debt['prior_stage1_reserved_rows']+additional
                or new.get('cumulative_reserved_rows')!=debt['cumulative_reserved_rows']
                or debt.get('source_proof_sha256')!=new.get('source_proof_sha256')
                or digest(comparison.parent/'source_proof.json',guard)!=debt['source_proof_sha256']):
                raise ValueError('fresh comparison debt or source proof does not reconcile')
            expected_reserved+=additional
        if (old.get("status") != "FAILED_NO_RETRY"
                or digest(original,guard) != new.get("original_failed_accounting_sha256")
                or new.get("reserved_rows") != expected_reserved
                or new.get("data_snapshot_hash") != old.get("data_snapshot_hash")
                or new.get("elapsed_seconds",0) < old.get("elapsed_seconds",0)):
            raise ValueError("acceptance addendum does not preserve failed debt/provenance")
        return addendum
    return original


def verify_ingest(work, guard):
    """Verify authenticated COMPLETE artifacts with a caller-supplied, charged guard.

    Real-source operators should use verify-ingest CLI so the cumulative clock
    is updated. This function cannot decode source CSVs or admit partial runs.
    """
    work = Path(work)
    guard()
    accounting = json.loads(accounting_file(work,guard).read_text(encoding="utf-8"))
    if accounting.get('publication_requires_no_resource_stop') and (work/'resource_stop.json').exists():
        raise ValueError('admission attempt has a terminal resource stop')
    manifest_path = work / "accepted" / "manifest.json"
    if (accounting.get("status") != "COMPLETE"
            or digest(manifest_path, guard) != accounting.get("accepted_manifest_sha256")):
        raise ValueError("manifest is not authenticated by complete accounting")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return _verify_manifest(work, manifest, guard)


def check_provenance(db, parsed, guard, batch_size=100000):
    """Compare exact keys in bounded ordinal ranges, not one archive-wide hash build."""
    if type(parsed) is not int or parsed < 0 or type(batch_size) is not int or batch_size <= 0:
        raise ValueError("provenance checks require bounded integer record ranges")
    provenance = ("source_month", "source_manifest_id", "source_member", "source_member_sha256",
                  "source_row_number", "row_outcome")
    for view, extra, forbidden in (("v_retained", ("content_sha256",), " OR o.row_outcome='EXACT_DUPLICATE'"),
                                    ("v_quality", (), "")):
        guard()
        if db.execute(f"SELECT count(*) FROM {view} WHERE record_index IS NULL OR record_index NOT BETWEEN 1 AND ?",
                      [parsed]).fetchone()[0]:
            raise ValueError("output provenance ordinal is outside the source population")
        mismatch = " OR ".join(f"r.{name} IS DISTINCT FROM o.{name}" for name in provenance + extra)
        for lower in range(1, parsed + 1, batch_size):
            guard()
            upper = min(parsed, lower + batch_size - 1)
            # Predicate both sides before joining, retaining exact comparisons while bounding the build.
            bad = db.execute(f"""SELECT count(*) FROM
              (SELECT * FROM {view} WHERE record_index BETWEEN ? AND ?) r LEFT JOIN
              (SELECT * FROM v_occurrences WHERE record_index BETWEEN ? AND ?) o USING(record_index)
              WHERE o.record_index IS NULL OR {mismatch}{forbidden}""",
              [lower, upper, lower, upper]).fetchone()[0]
            if bad:
                raise ValueError("output provenance differs from reconciled occurrences")


def _verify_manifest(work, manifest, guard):
    from src.v2.data.verification import check_ordinals, reserve_phase, output_root
    owner = getattr(guard, '__self__', None)
    if isinstance(owner, ResourceGuard):
        reserve_phase(owner, spill_bytes=1024**3)
    accepted = output_root(work, manifest)
    if manifest.get("status") != "INITIAL_BATCH_PASS":
        raise ValueError("no accepted manifest")
    for entry in manifest.get("canonical_inputs", []):
        path = Path(entry["path"])
        if (not path.resolve().is_relative_to(work.parent.resolve())
                or path.stat().st_size != entry["bytes"] or digest(path, guard) != entry["sha256"]):
            raise ValueError("canonical input size/hash/provenance mismatch")
    expected_paths = set()
    for entry in manifest["files"]:
        path = (accepted / entry["path"]).resolve()
        if not path.is_relative_to(accepted.resolve()) or path in expected_paths:
            raise ValueError("unsafe or duplicate manifest output path")
        expected_paths.add(path)
        if path.stat().st_size != entry["bytes"] or digest(path, guard) != entry["sha256"]:
            raise ValueError("output size/hash mismatch")
    actual_paths = {p.resolve() for p in accepted.rglob("*.parquet")}
    if actual_paths != expected_paths:
        raise ValueError("manifest output set differs")
    db = connection(work)
    try:
        def count(path):
            guard()
            return db.execute("SELECT count(*) FROM read_parquet(?,hive_partitioning=false)", [str(path)]).fetchone()[0]
        occurrences = accepted / "occurrences.parquet"
        parsed = count(occurrences)
        outcomes = dict(db.execute("SELECT row_outcome,count(*) FROM read_parquet(?,hive_partitioning=false) GROUP BY 1", [str(occurrences)]).fetchall())
        if parsed != manifest["parsed_rows"] or outcomes != manifest["row_outcomes"] or not set(outcomes) <= KINDS:
            raise ValueError("source-to-occurrence accounting mismatch")
        canonical_files = list(accepted.glob("source_month=*/canonical.parquet"))
        canonical = sum(count(path) for path in canonical_files)
        quarantine = count(accepted / "quarantine.parquet")
        quality = count(accepted / "quality.parquet")
        if (canonical != outcomes.get("CANONICAL", 0)
                or canonical + quarantine + outcomes.get("EXACT_DUPLICATE", 0) != parsed or quality != 2 * parsed):
            raise ValueError("canonical/quarantine/endpoint accounting mismatch")
        for path in canonical_files:
            month = path.parent.name.split("=", 1)[1]
            invalid = db.execute("""SELECT count(*) FROM read_parquet(?,hive_partitioning=false)
                                    WHERE row_outcome<>'CANONICAL' OR source_month<>?""", [str(path), month]).fetchone()[0]
            if invalid:
                raise ValueError("canonical partition contains the wrong record class/month")
        if db.execute("SELECT count(*) FROM read_parquet(?) WHERE row_outcome IN ('CANONICAL','EXACT_DUPLICATE')",
                      [str(accepted / "quarantine.parquet")]).fetchone()[0]:
            raise ValueError("quarantine partition contains accepted/deduplicated records")
        db.read_parquet(str(occurrences), hive_partitioning=False).create_view("v_occurrences")
        db.read_parquet([str(p) for p in canonical_files] + [str(accepted / "quarantine.parquet")],
                        hive_partitioning=False).create_view("v_retained")
        db.read_parquet(str(accepted / "quality.parquet"), hive_partitioning=False).create_view("v_quality")
        check_ordinals(db, 'v_occurrences', parsed, guard, complete=True)
        check_ordinals(db, 'v_retained', parsed, guard)
        if db.execute("SELECT count(*) FROM v_quality WHERE direction IS NULL OR direction NOT IN ('arrivals','departures')").fetchone()[0]:
            raise ValueError("directional provenance coverage is not one endpoint per occurrence")
        for direction in ('departures', 'arrivals'):
            db.execute(f"CREATE VIEW v_{direction} AS SELECT * FROM v_quality WHERE direction='{direction}'")
            check_ordinals(db, f'v_{direction}', parsed, guard, complete=True)
        check_provenance(db, parsed, guard)
        bad_buckets = db.execute("""SELECT count(*) FROM v_quality WHERE
          (instant_utc IS NOT NULL AND time_bucket_utc IS DISTINCT FROM date_trunc('hour',instant_utc))
          OR (instant_utc IS NULL AND time_bucket_utc IS NOT NULL)""").fetchone()[0]
        if bad_buckets:
            raise ValueError("quality bucket is not a physical UTC-hour boundary")
        bad = db.execute("""SELECT count(*) FROM read_parquet(?)
                           WHERE production_eligible IS NOT NULL OR replay_eligible IS DISTINCT FROM FALSE""", [str(accepted / "quality.parquet")]).fetchone()[0]
        if bad:
            raise ValueError("unverified production or replay eligibility was published")
        import pyarrow as pa
        import pyarrow.parquet as pq

        arrow_rows = timestamp_samples = 0
        for path in canonical_files:
            guard()
            parquet = pq.ParquetFile(path)
            arrow_rows += parquet.metadata.num_rows
            for name in ("started_at_utc", "ended_at_utc"):
                if parquet.schema_arrow.field(name).type != pa.timestamp("us", tz="UTC"):
                    raise ValueError("canonical timestamp lost its typed UTC semantics")
            for number in range(parquet.metadata.num_row_groups):
                group = parquet.metadata.row_group(number)
                for name in ("start_station_version", "end_station_version",
                             "production_departure_eligible", "production_arrival_eligible"):
                    stats = group.column(parquet.schema_arrow.get_field_index(name)).statistics
                    if group.num_rows and (stats is None or stats.null_count != group.num_rows):
                        raise ValueError("unverified production identity/eligibility is not NULL")
            if parquet.metadata.num_row_groups:
                sample = parquet.read_row_group(0, columns=["started_at_raw", "ended_at_raw",
                                                           "started_at_utc", "ended_at_utc"]).slice(0, 5)
                for record in sample.to_pylist():
                    for side in ("started_at", "ended_at"):
                        instant = datetime.fromisoformat(record[side + "_raw"])
                        if instant.tzinfo is None:
                            instant = instant.replace(tzinfo=ZoneInfo("America/New_York"))
                        if instant.astimezone(timezone.utc) != record[side + "_utc"]:
                            raise ValueError("independent timestamp sample reconciliation failed")
                    timestamp_samples += 1
        if arrow_rows != canonical:
            raise ValueError("Arrow/DuckDB canonical counts disagree")
        return {"status": "PASS", "parsed_rows": parsed, "canonical_rows": canonical,
                "quarantine_rows": quarantine, "quality_rows": quality,
                "files_verified": len(expected_paths), "source_rows_parsed_this_operation": 0,
                "arrow_canonical_rows": arrow_rows, "independent_timestamp_samples": timestamp_samples}
    finally:
        db.close()


def ingest(specs, workspace, limits=Limits(), *, policies=None, operation="ingest", parent=None, history=None):
    """One durable source attempt. Failed/active states require explicit external reconciliation."""
    # Conservatively charge two seconds per entry for interpreter/CLI startup and final report I/O.
    operation_started = time.monotonic() - 2
    import psutil
    import pyarrow as pa
    import pyarrow.parquet as pq

    if not specs or operation not in {"ingest", "source-audit", "verify-ingest"}:
        raise ValueError("unsupported operation or empty source registry")
    if any(k in POLICIES and v != POLICIES[k] for k, v in (policies or {}).items()):
        raise ValueError("unsupported transformation policy; no cache or source processing admitted")
    if any(k not in POLICIES for k in (policies or {})):
        raise ValueError("target/mapping policies belong to downstream eligibility, not parsed canonical cache")
    workspace = Path(workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    lock = workspace / "writer.lock"
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    guard = None
    state = None
    prior_seconds = 0
    state_path = workspace / "accounting.json"
    try:
        key = snapshot_key(specs, policies)
        parent = Path(parent).resolve() if parent is not None else None
        parent_pin = digest(parent / "accepted/manifest.json", lambda: None) if parent else None
        if parent:
            key = hashlib.sha256(json.dumps([key, parent_pin]).encode()).hexdigest()
        if state_path.exists():
            state = json.loads(state_path.read_text())
            if (not isinstance(state, dict) or type(state.get("reserved_rows")) is not int
                    or not 0 <= state["reserved_rows"] <= limits.max_rows
                    or type(state.get("elapsed_seconds")) not in (int, float)
                    or not math.isfinite(state["elapsed_seconds"]) or state["elapsed_seconds"] < 0
                    or not isinstance(state.get("operations"), list) or state.get("limits") != asdict(limits)):
                state = None
                raise ValueError("corrupt or incompatible accounting; do not overwrite")
            if state.get("status") not in {"COMPLETE", "AUDITED"}:
                state = None
                raise ValueError("previous attempt active/failed/closed; retry not authorized")
            if state.get("data_snapshot_hash") != key:
                state = None
                raise ValueError("snapshot changed; existing namespace is immutable")
            prior_seconds = state["elapsed_seconds"]
        else:
            if operation == "verify-ingest":
                raise ValueError("no existing ingestion to verify")
            state = {"authorization": "Stage 1 initial batch; no automatic reparse retry",
                     "data_snapshot_hash": key, "status": "NEW", "reserved_rows": 0,
                     "elapsed_seconds": 0, "limits": asdict(limits), "operations": []}
            if history:
                state["prior_history"] = history
                state["cumulative_reserved_rows"] = history["reserved_rows"]
        if prior_seconds >= limits.max_seconds:
            state = None
            raise LimitExceeded("cumulative runtime exhausted")
        if psutil.virtual_memory().available < limits.min_available_start:
            state = None
            raise LimitExceeded("available RAM below preflight reserve")
        previous_state = dict(state)
        state["status"] = "ACTIVE_NO_RETRY"
        save_json(state_path, state, expected=previous_state if state_path.exists() else None)
        from src.v2.data.cached_batches import SampledResourceGuard
        guard = SampledResourceGuard(workspace if parent else workspace.parent, max_seconds=limits.max_seconds - prior_seconds,
                              max_rss=limits.max_rss, max_disk=limits.max_disk,
                              min_free=limits.min_free, min_available_ram=limits.min_available_runtime)
        guard.started = operation_started
        guard.start()
        accepted = workspace / "accepted"
        manifest_path = accepted / "manifest.json"
        if manifest_path.exists():
            if digest(manifest_path, guard.check) != state.get("accepted_manifest_sha256"):
                raise ValueError("published manifest hash differs from durable acceptance anchor")
            for spec in specs:
                audit_archive(spec, limits, guard.check)
            published = json.loads(manifest_path.read_text())
            checked = _verify_manifest(workspace, published, guard.check)
            result = dict(published, cache_hit=True,
                          source_rows_parsed_this_operation=0, verification=checked)
            state["status"] = "COMPLETE"
        elif operation == "verify-ingest":
            raise ValueError("no published ingestion to verify")
        elif operation == "source-audit":
            result = {"status": "SOURCE_METADATA_AUDIT_ONLY", "archives": [audit_archive(s, limits, guard.check) for s in specs],
                      "source_rows_parsed_this_operation": 0, "cache_hit": False}
            state["status"] = "AUDITED"
        else:
            if any(p.name not in {"accounting.json", "writer.lock"} for p in workspace.iterdir()):
                raise ValueError("nonempty failed namespace; reparse retry not authorized")
            staging = workspace / "staging"
            staging.mkdir()
            accepted.mkdir()
            ledger = sqlite3.connect(workspace / "identities.sqlite")
            writer = None
            try:
                ledger.execute("PRAGMA cache_size=-32768")
                ledger.execute("PRAGMA temp_store=FILE")
                ledger.execute("PRAGMA max_page_count=" + str(524288 if parent else 262144))
                ledger.execute("CREATE TABLE ids(ride_id TEXT PRIMARY KEY, content_hash BLOB NOT NULL, first_row INTEGER NOT NULL, conflict INTEGER NOT NULL, occurrences INTEGER NOT NULL) WITHOUT ROWID")
                schema = arrow_schema().append(pa.field("record_index", pa.int64()))
                members, staging_files, batch, identity_batch = [], [], [], []
                parsed = 0
                parent_manifest = None
                if parent:
                    with timed_operation(workspace,'accepted_parent_authentication'):
                        verify_ingest(parent, guard.check)
                        if digest(parent / "accepted/manifest.json", guard.check) != parent_pin:
                            raise ValueError("parent manifest changed during authentication")
                    parent_manifest = json.loads((parent / "accepted/manifest.json").read_text())
                    if parent_manifest.get("policies") != POLICIES:
                        raise ValueError("parent parsed policies differ from admitted interpretation")
                    inputs = parent_manifest.get("canonical_inputs")
                    if inputs is None:
                        if parent_manifest["parsed_rows"] != parent_manifest["canonical_rows"]:
                            raise ValueError("parent lacks complete immutable source caches")
                        inputs = [{"path": str(p.resolve())} for p in sorted((parent / "accepted").glob("source_month=*/canonical.parquet"))]
                    staging_files.extend(Path(p["path"]).resolve() for p in inputs)
                    if any(not p.is_relative_to(workspace.parent.resolve()) for p in staging_files):
                        raise ValueError("parent canonical inputs are outside the retained workspace")
                    members.extend(parent_manifest["members"])
                    with timed_operation(workspace,'cached_parent_identity_reconciliation'):
                        for path in staging_files:
                            # Cached histories need no CSV reservation; amortize SQLite commits in bounded batches.
                            for rows in pq.ParquetFile(path).iter_batches(batch_size=10000, columns=["ride_id_dedup_key", "content_sha256", "record_index"]):
                                guard.check()
                                values = [(r["ride_id_dedup_key"], bytes.fromhex(r["content_sha256"]), r["record_index"]) for r in rows.to_pylist() if r["ride_id_dedup_key"] is not None]
                                ledger.executemany("""INSERT INTO ids VALUES(?,?,?,0,1) ON CONFLICT(ride_id) DO UPDATE SET
                                  first_row=min(ids.first_row,excluded.first_row), conflict=max(ids.conflict,ids.content_hash<>excluded.content_hash),occurrences=ids.occurrences+1""", values)
                                ledger.commit()
                                parsed += rows.num_rows
                    if parsed != parent_manifest["parsed_rows"]:
                        raise ValueError("parent canonical input population does not reconcile")
                inherited = parsed
                source_start = parsed
                def reserve(count):
                    if state["reserved_rows"] + count > limits.max_rows:
                        raise LimitExceeded("cumulative parsed-row ceiling")
                    candidate = dict(state, reserved_rows=state["reserved_rows"] + count,
                                     elapsed_seconds=prior_seconds + guard.measurements()["runtime_seconds"])
                    if history:
                        candidate["cumulative_reserved_rows"] = history["reserved_rows"] + candidate["reserved_rows"]
                        if candidate["cumulative_reserved_rows"] > history["row_ceiling"]:
                            raise LimitExceeded("combined source-row ceiling")
                    save_json(state_path, candidate, expected=state)
                    state.update(candidate)
                def flush():
                    if not batch:
                        return
                    guard.check()
                    ledger.executemany("""INSERT INTO ids VALUES(?,?,?,0,1) ON CONFLICT(ride_id) DO UPDATE SET
                      conflict=max(ids.conflict, ids.content_hash<>excluded.content_hash), occurrences=ids.occurrences+1""", identity_batch)
                    ledger.commit()
                    writer.write_table(pa.Table.from_pylist(batch, schema=schema))
                    batch.clear()
                    identity_batch.clear()
                    guard.check()
                for number, spec in enumerate(specs):
                    file = staging / f"source-{number:03d}.parquet"
                    staging_files.append(file)
                    writer = pq.ParquetWriter(file, schema, compression="zstd")
                    try:
                        with timed_operation(workspace,'archive_csv_transform_and_identity_writes'):
                            for raw in stream_archive(spec, limits, reserve, guard.check, members):
                                source_member = raw.pop("source_member")
                                ordinal = raw.pop("source_row_number")
                                member_hash = raw.pop("source_member_sha256")
                                row = canonicalize(raw, spec.source_month, spec.sha256, source_member, member_hash, ordinal)
                                parsed += 1
                                batch.append(dict(vars(row), record_index=parsed))
                                if row.ride_id_dedup_key:
                                    identity_batch.append((row.ride_id_dedup_key, bytes.fromhex(row.content_sha256), parsed))
                                if len(batch) >= limits.batch_size:
                                    flush()
                                if parsed % 100_000 == 0:
                                    print(f"Stage1 parsed={parsed:,} members_eof={len(members)}", flush=True)
                            flush()
                    finally:
                        writer.close()
                        writer = None
                if parent:
                    save_json(workspace/"source_checkpoint.json", dict(
                        source_rows_parsed=parsed-source_start, members=members,
                        parent_manifest_sha256=parent_pin,
                        canonical_inputs=[{"path":str(p.resolve()),"bytes":p.stat().st_size,
                            "sha256":digest(p,guard.check)} for p in staging_files]))
                    state["source_checkpoint_sha256"] = digest(workspace/"source_checkpoint.json",guard.check)
                    save_json(workspace/"accounting.json",state)
                identities = staging / "identities.parquet"
                identity_schema = pa.schema([("ride_id", pa.string()), ("first_row", pa.int64()),
                                             ("conflict", pa.int32()), ("occurrences", pa.int64())])
                if not parent:
                    with pq.ParquetWriter(identities, identity_schema, compression="zstd") as output:
                        cursor = ledger.execute("SELECT ride_id,first_row,conflict,occurrences FROM ids ORDER BY ride_id")
                        while rows := cursor.fetchmany(1000):
                            guard.check()
                            output.write_table(pa.Table.from_pylist([dict(zip(identity_schema.names, r)) for r in rows], schema=identity_schema))
            finally:
                if writer is not None:
                    writer.close()
                ledger.close()
            if parent:
                from src.v2.data.reconcile import finalize_ledger
                with timed_operation(workspace,'cross_month_finalization_and_output_writes'):
                    metrics = finalize_ledger(staging_files, workspace / "identities.sqlite", accepted, guard.check)
            else:
                metrics = finalize(staging_files, identities, accepted, guard.check)
            if metrics["parsed_rows"] != parsed or sum(m["parsed_rows"] for m in members) != parsed:
                raise ValueError("member/record accounting mismatch")
            with timed_operation(workspace,'output_file_authentication'):
                files = [{"path": p.relative_to(accepted).as_posix(), "bytes": p.stat().st_size,
                          "sha256": digest(p, guard.check)} for p in sorted(accepted.rglob("*.parquet"))]
            result = dict(metrics, status="INITIAL_BATCH_PASS", data_snapshot_hash=key,
                          run_id=workspace.name, policies=POLICIES, parser_code_hashes=code_hashes(),
                          timestamp_policy_basis=POLICY_BASIS, provider_timezone_verified=False,
                          provider_checksum="NOT_VERIFIED", remote_byte_identity="NOT_VERIFIED",
                          independent_member_list="NOT_VERIFIED",
                          target_context=TARGET_DEFINITION, raw_quality_target_independent=True,
                          historical_station_validity="NOT_VERIFIED", calendar_window_complete="NOT_VERIFIED",
                          source_snapshot_complete=True, not_production_target_data=True,
                          source_rows_parsed_this_operation=parsed-inherited, cache_hit=False,
                          members=members, files=files,
                          sources=[{"source_month": s.source_month, "source_url": s.source_url,
                                    "zip_sha256": s.sha256, "zip_bytes": s.path.stat().st_size} for s in specs],
                          dependencies={k: importlib.metadata.version(k) for k in ("pyarrow", "duckdb", "psutil", "tzdata")})
            if parent:
                result["parent_manifest_sha256"] = parent_pin
                result["sources"] = parent_manifest["sources"] + result["sources"]
                result["canonical_inputs"] = [{"path": str(p.resolve()), "bytes": p.stat().st_size,
                    "sha256": digest(p, guard.check)} for p in staging_files]
            guard.check()
            from src.v2.data.verification import checkpoint_outputs
            state['output_descriptor_sha256'] = checkpoint_outputs(workspace, result, guard.check)
            save_json(state_path, state)
            with timed_operation(workspace,'typed_manifest_verification'):
                result["verification"] = _verify_manifest(workspace, result, guard.check)
            from src.v2.data.recovery import verify_candidate_cache
            save_json(workspace / "candidate_manifest.json", result)
            state["status"] = "PENDING_CACHE_CHECK"
            state["candidate_manifest_sha256"] = digest(workspace / "candidate_manifest.json", guard.check)
            save_json(state_path, state)
            with timed_operation(workspace,'zero_source_reparse_cache_verification'):
                cache = verify_candidate_cache(workspace, guard.check)
            result["cache_reuse"] = cache
            # COMPLETE and the public marker must follow the zero-reparse candidate check.
            with timed_operation(workspace,'atomic_manifest_publication'):
                save_json(manifest_path, result)
                state["status"] = "COMPLETE"
                state["accepted_manifest_sha256"] = digest(manifest_path, guard.check)
        guard.check()
        state["elapsed_seconds"] = prior_seconds + guard.measurements()["runtime_seconds"]
        state["operations"].append({"operation": operation, "status": state["status"],
                                    "source_rows_parsed": result["source_rows_parsed_this_operation"],
                                    "resources": guard.measurements()})
        save_json(state_path, state)
        return dict(result, reserved_rows=state["reserved_rows"], accounting=state,
                    source_processing_seconds=state["elapsed_seconds"])
    except BaseException as exc:
        if state is not None and guard is not None:
            state["status"] = "FAILED_NO_RETRY"
            state["elapsed_seconds"] = prior_seconds + guard.measurements()["runtime_seconds"]
            state["error"] = type(exc).__name__ + ": " + str(exc)
            try:
                save_json(state_path, state)
            except OSError:
                # Preserve the pending candidate and fail closed; never reset uncertain accounting.
                pass
        raise
    finally:
        if guard is not None:
            guard.stop()
        lock.unlink()
