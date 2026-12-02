"""One separately authorized fresh April stream; preserve all failed-run accounting."""

import argparse
import copy
import hashlib
import json
import math
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from scripts.stage0_audit import LimitExceeded, digest
from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.contracts.trip import CanonicalTrip, arrow_schema
from src.v2.data import ingest as pipeline
from src.v2.data.canonical import canonicalize
from src.v2.data.recovery import verify_candidate_cache, verify_recipe
from src.v2.data.zipstream import stream_archive


def compare_stream(spec, failed, limits, reserve, guard, completed, progress, *, start_offset=0):
    """Authenticate every retained field against freshly decoded original source rows."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    paths = sorted((failed / "staging").glob("source-*.parquet"))
    if len(paths) != 1:
        raise ValueError("expected exactly one retained source partition")
    schema = arrow_schema().append(pa.field("record_index", pa.int64()))
    parquet = pq.ParquetFile(paths[0])
    if not parquet.schema_arrow.equals(schema):
        raise ValueError("retained staging schema differs from canonical contract")
    batches = iter(parquet.iter_batches(batch_size=limits.batch_size))
    expected, count = [], 0

    def compare():
        guard()
        actual = next(batches, None)
        wanted = pa.Table.from_pylist(expected, schema=schema)
        if actual is None or not wanted.equals(pa.Table.from_batches([actual])):
            raise ValueError("fresh source differs from retained canonical transformation/provenance")
        expected.clear()

    for raw in stream_archive(spec, limits, reserve, guard, completed):
        count += 1
        progress["source_csv_rows_parsed"] = count
        member, ordinal, member_hash = (raw.pop(name) for name in
                                       ("source_member", "source_row_number", "source_member_sha256"))
        expected.append(dict(vars(canonicalize(raw, spec.source_month, spec.sha256,
                                               member, member_hash, ordinal)), record_index=start_offset+count))
        if len(expected) == limits.batch_size:
            compare()
        if count % 100000 == 0:
            print(f"Fresh source rows authenticated={count:,}", flush=True)
    if expected:
        compare()
    if next(batches, None) is not None or count != parquet.metadata.num_rows:
        raise ValueError("fresh source and retained row populations differ")
    return count


def reconcile(spec, failed, work, total, guard, *, source_paths=None, batch_size=100000, identity_reference=None,
              checkpoint_scope=None, progress=None, on_range=None):
    """Derive duplicate outcomes from authenticated rows, then compare every output value."""
    if type(batch_size) is not int or batch_size<=0:
        raise ValueError('comparison batch size must be a positive integer')
    ranges = [] if progress is None else progress.get('ranges', [])
    if progress is not None and (checkpoint_scope is None or progress.get('scope')!=checkpoint_scope
            or progress.get('total')!=total or progress.get('batch_size')!=batch_size
            or not isinstance(ranges,list) or len(ranges)>(total+batch_size-1)//batch_size):
        raise ValueError('range checkpoint scope or population differs')
    for number, entry in enumerate(ranges):
        lower=number*batch_size+1
        if (entry.get('lower')!=lower or entry.get('upper')!=min(total,lower+batch_size-1)
                or not isinstance(entry.get('outcomes'),dict)
                or any(k not in pipeline.KINDS or type(v) is not int or v<1 for k,v in entry['outcomes'].items())
                or sum(entry['outcomes'].values())!=entry['upper']-lower+1):
            raise ValueError('range checkpoint coverage or counts differ')
    if (progress is not None or on_range is not None) and source_paths is None:
        raise ValueError('range checkpoint requires authenticated canonical inputs')
    db = pipeline.connection(work)
    try:
        paths = source_paths or [str(failed/"staging/source-000.parquet")]
        db.read_parquet([str(p) for p in paths], hive_partitioning=False, union_by_name=True).project(
            ",".join(list(CanonicalTrip.__dataclass_fields__)+["record_index"])).create_view("staged")
        guard()
        population = db.execute("SELECT count(*),count(ride_id_dedup_key),count(DISTINCT ride_id_dedup_key) FROM staged").fetchone() if source_paths is None else None
        if identity_reference is not None:
            if source_paths is None or digest(Path(identity_reference['path']), guard) != identity_reference['sha256']:
                raise ValueError('reused identity reference is not authenticated')
            db.read_parquet(identity_reference['path']).create_view('ids')
            if db.execute('SELECT count(*) FROM ids').fetchone()[0] != identity_reference['identity_rows']:
                raise ValueError('reused identity population differs')
        elif source_paths is not None:
            # Independent hash partitions bound duplicate aggregation without trusting producer decisions.
            ids=work/'independent_ids'
            ids.mkdir(exist_ok=True)
            for part in range(32):
                pipeline.write_query(db,f"SELECT ride_id_dedup_key AS ride_id,min(record_index) AS first_row,min(content_sha256)<>max(content_sha256) AS conflict FROM staged WHERE ride_id_dedup_key IS NOT NULL AND hash(ride_id_dedup_key)%32={part} GROUP BY 1",ids/f'{part:02d}.parquet',guard)
            db.read_parquet(str(ids/'*.parquet')).create_view('ids')
            population=None
        if population == (total, total, total):
            db.execute("CREATE VIEW s AS SELECT *,record_index AS duplicate_of,row_status AS row_outcome FROM staged")
            conflicting_ids = 0
        else:
            # Compact identity reconciliation is only needed when the unique-ID proof fails.
            if source_paths is None:
                db.execute("""CREATE TEMP TABLE ids AS SELECT ride_id_dedup_key AS ride_id,
              min(record_index) AS first_row,min(content_sha256)<>max(content_sha256) AS conflict
              FROM staged WHERE ride_id_dedup_key IS NOT NULL GROUP BY 1""")
            db.execute("""CREATE VIEW s AS SELECT a.*,i.first_row AS duplicate_of,
              CASE WHEN a.ride_id_dedup_key IS NULL THEN 'MISSING_RIDE_ID'
                   WHEN i.conflict THEN 'CONFLICTING_RIDE_ID'
                   WHEN a.record_index<>i.first_row THEN 'EXACT_DUPLICATE'
                   ELSE a.row_status END AS row_outcome
              FROM staged a LEFT JOIN ids i ON a.ride_id_dedup_key=i.ride_id""")
            conflicting_ids = db.execute("SELECT count(*) FROM ids WHERE conflict").fetchone()[0]
        accepted = failed / "accepted"
        db.read_parquet([str(p) for p in accepted.glob("source_month=*/canonical.parquet")]
                        + [str(accepted / "quarantine.parquet")], hive_partitioning=False).create_view("t")
        db.read_parquet(str(accepted / "occurrences.parquet"), hive_partitioning=False).create_view("o")
        db.read_parquet(str(accepted / "quality.parquet"), hive_partitioning=False).create_view("q")
        common = ("source_month", "source_manifest_id", "source_member", "source_member_sha256", "source_row_number")
        comparisons = {"t": list(CanonicalTrip.__dataclass_fields__),
                       "o": list(common) + ["ride_id_raw", "content_sha256"]}
        outcomes_by_batch=Counter()
        for entry in ranges:
            outcomes_by_batch.update(entry['outcomes'])
        for lower in range(1, total + 1, batch_size):
            guard()
            upper = min(total, lower + batch_size-1)
            if lower <= len(ranges)*batch_size:
                continue
            if source_paths is not None:
                # Materialize only the current keys; a global identity hash join exceeds 512 MB.
                db.execute(f"CREATE OR REPLACE TEMP TABLE batch_ids AS SELECT * FROM ids WHERE ride_id IN (SELECT ride_id_dedup_key FROM staged WHERE record_index BETWEEN {lower} AND {upper})")
                # Reusing this bounded materialization avoids repeating the wide source join four times.
                db.execute('DROP VIEW IF EXISTS s')
                db.execute(f"""CREATE OR REPLACE TEMP TABLE batch_source AS SELECT a.*,i.first_row AS duplicate_of,
                  CASE WHEN a.ride_id_dedup_key IS NULL THEN 'MISSING_RIDE_ID'
                       WHEN i.conflict THEN 'CONFLICTING_RIDE_ID'
                       WHEN a.record_index<>i.first_row THEN 'EXACT_DUPLICATE'
                       ELSE a.row_status END AS row_outcome
                  FROM (SELECT * FROM staged WHERE record_index BETWEEN {lower} AND {upper}) a
                  LEFT JOIN batch_ids i ON a.ride_id_dedup_key=i.ride_id""")
                db.execute('CREATE VIEW s AS SELECT * FROM batch_source')
                batch_outcomes=dict(db.execute('SELECT row_outcome,count(*) FROM s GROUP BY 1').fetchall())
                if sum(batch_outcomes.values())!=upper-lower+1:
                    raise ValueError('source ordinal range population differs')
                outcomes_by_batch.update(batch_outcomes)
            for view, fields in comparisons.items():
                different = " OR ".join(f"x.{n} IS DISTINCT FROM s.{n}" for n in fields + ["row_outcome", "duplicate_of"])
                bad = db.execute(f"""SELECT count(*) FROM
                  (SELECT * FROM {view} WHERE record_index BETWEEN ? AND ?) x LEFT JOIN
                  (SELECT * FROM s WHERE record_index BETWEEN ? AND ?) s USING(record_index)
                  WHERE s.record_index IS NULL OR {different}""", [lower, upper, lower, upper]).fetchone()[0]
                if bad:
                    raise ValueError("retained output differs from freshly authenticated source")
            for side, direction, field, candidate in (("start", "departures", "started_at", "departure"),
                                                       ("end", "arrivals", "ended_at", "arrival")):
                mapping = {name: name for name in common + ("reason_codes", "row_outcome")}
                mapping.update(raw_station_id=side+"_station_raw", identity_status=side+"_identity_status",
                               raw_timestamp=field+"_raw", instant_utc=field+"_utc", time_status=side+"_time_status",
                               candidates_utc=side+"_candidates_utc", raw_id_time_candidate=candidate+"_candidate")
                different = " OR ".join(f"x.{n} IS DISTINCT FROM s.{value}" for n, value in mapping.items())
                bad = db.execute(f"""SELECT count(*) FROM
                  (SELECT * FROM q WHERE direction=? AND record_index BETWEEN ? AND ?) x LEFT JOIN
                  (SELECT * FROM s WHERE record_index BETWEEN ? AND ?) s USING(record_index)
                  WHERE s.record_index IS NULL OR {different}""", [direction, lower, upper, lower, upper]).fetchone()[0]
                if bad:
                    raise ValueError("directional ledger differs from freshly authenticated source")
            if on_range is not None:
                ranges.append(dict(lower=lower,upper=upper,outcomes=batch_outcomes))
                on_range(dict(scope=checkpoint_scope,total=total,batch_size=batch_size,ranges=list(ranges)))
            if upper % 500000 == 0 or upper == total:
                print(f"Fresh output values reconciled={upper:,}", flush=True)
        outcomes = dict(outcomes_by_batch) if source_paths is not None else dict(db.execute("SELECT row_outcome,count(*) FROM s GROUP BY 1").fetchall())
        if dict(db.execute("SELECT row_outcome,count(*) FROM o GROUP BY 1").fetchall()) != outcomes:
            raise ValueError("fresh duplicate/outcome counts differ from occurrences")
        endpoints = [dict(zip(("direction", "identity_status", "endpoints"), r)) for r in
                     db.execute("SELECT direction,identity_status,count(*) FROM q GROUP BY 1,2 ORDER BY 1,2").fetchall()]
        for entry in endpoints:
            entry.update(denominator=total, rate=entry["endpoints"]/total if total else None)
        temporal = [dict(zip(("direction", "time_status", "endpoints"), r)) for r in
                    db.execute("SELECT direction,time_status,count(*) FROM q GROUP BY 1,2 ORDER BY 1,2").fetchall()]
        by_outcome = [dict(zip(("direction", "row_outcome", "endpoints", "raw_candidates"), r)) for r in
                      db.execute("SELECT direction,row_outcome,count(*),sum(raw_id_time_candidate::INTEGER) FROM q GROUP BY 1,2 ORDER BY 1,2").fetchall()]
        from src.v2.data.reconcile import logical_digest
        logical=logical_digest(db,accepted/"occurrences.parquet",total,guard)
        return {"parsed_rows": total, "row_outcomes": outcomes, "canonical_rows": outcomes.get("CANONICAL", 0),
                "conflicting_ride_ids": conflicting_ids, "endpoint_summary": endpoints, "timestamp_summary": temporal,
                "endpoint_by_row_outcome": by_outcome, "logical_content_sha256": logical,
                "endpoint_denominator": "all parsed occurrences including quarantines and duplicates"}
    finally:
        db.close()


def verify_fresh(spec, failed, work, authority, limits):
    """Spend one new row grant while retaining the original cumulative resource limits."""
    import psutil

    started = time.monotonic() - 2
    failed, work = Path(failed), Path(work)
    work.mkdir(exist_ok=False)
    prior = authority["prior_elapsed_seconds"]
    state = {"status": "ACTIVE_FRESH_VERIFICATION_NO_RETRY", "reserved_rows": authority["prior_reserved_rows"],
             "additional_reserved_rows": 0, "source_csv_rows_parsed": 0, "elapsed_seconds": prior,
             "limits": dict(asdict(limits), max_rows=authority["cumulative_row_ceiling"]),
             "interrupted_processing_upper_bound_seconds": limits.max_seconds}
    state_path, guard = work / "accounting.json", None
    save_json(state_path, state)
    durable = dict(state)
    try:
        if (not isinstance(prior, (int, float)) or not math.isfinite(prior) or prior < 0
                or prior >= limits.max_seconds or authority["original_limits"] != asdict(limits)):
            raise ValueError("prior runtime or original resource limits are not admissible")
        if (any(type(authority.get(n)) is not int or authority[n] <= 0 for n in
                ("prior_reserved_rows", "additional_rows", "cumulative_row_ceiling"))
                or state["reserved_rows"] + authority["additional_rows"] > authority["cumulative_row_ceiling"]):
            raise ValueError("invalid additional/cumulative row authorization")
        if psutil.virtual_memory().available < limits.min_available_start:
            raise RuntimeError("available RAM below preflight reserve")
        extra = tuple(p for p in work.parent.rglob("*") if p.is_file() and not p.is_relative_to(work))
        guard = ResourceGuard(work, max_seconds=limits.max_seconds-prior, max_rss=limits.max_rss,
                              max_disk=limits.max_disk, min_free=limits.min_free, extra_files=extra,
                              min_available_ram=limits.min_available_runtime)
        guard.started = started
        guard.start()
        receipts = {str(p): digest(Path(p), guard.check) for p in authority["prior_receipts"]}
        if receipts != authority["prior_receipts"]:
            raise ValueError("prior receipt identity differs; no accounting reset permitted")
        old = json.loads((failed / "accounting.json").read_text())
        if (old.get("status") != "FAILED_NO_RETRY" or old.get("reserved_rows") != state["reserved_rows"]
                or old.get("limits") != asdict(limits) or old.get("elapsed_seconds", math.inf) > prior
                or (failed / "writer.lock").exists() or (failed / "accepted/manifest.json").exists()):
            raise ValueError("failed input accounting/publication is not admissible")
        key = verify_recipe(spec, authority, old, guard.check)
        protected = sorted((failed / "staging").glob("*.parquet")) + sorted((failed / "accepted").rglob("*.parquet"))
        hashes = {str(p): digest(p, guard.check) for p in protected}

        def reserve(count):
            guard.check()
            if (type(count) is not int or count <= 0
                    or state["additional_reserved_rows"] + count > authority["additional_rows"]
                    or state["reserved_rows"] + count > authority["cumulative_row_ceiling"]):
                raise LimitExceeded("approved additional/cumulative row reservation ceiling")
            candidate = dict(state, additional_reserved_rows=state["additional_reserved_rows"]+count,
                             reserved_rows=state["reserved_rows"]+count,
                             elapsed_seconds=prior+guard.measurements()["runtime_seconds"])
            save_json(state_path, candidate, expected=durable)
            state.update(candidate)
            durable.update(copy.deepcopy(candidate))

        members = []
        state["members"] = members
        total = compare_stream(spec, failed, limits, reserve, guard.check, members, state)
        state.update(source_csv_rows_parsed=total, members=members)
        save_json(state_path, state)
        metrics = reconcile(spec, failed, work, total, guard.check)
        if digest(spec.path, guard.check) != spec.sha256:
            raise ValueError("source ZIP changed during verification")
        accepted = work / "accepted"
        accepted.mkdir()
        files = []
        for source in sorted((failed / "accepted").rglob("*.parquet")):
            destination = accepted / source.relative_to(failed / "accepted")
            destination.parent.mkdir(parents=True, exist_ok=True)
            with source.open("rb") as incoming, destination.open("xb") as outgoing:
                while block := incoming.read(1024**2):
                    guard.check()
                    outgoing.write(block)
            value = digest(destination, guard.check)
            if value != hashes[str(source)]:
                raise ValueError("verified candidate copy changed bytes")
            files.append({"path": destination.relative_to(accepted).as_posix(), "bytes": destination.stat().st_size, "sha256": value})
        manifest = dict(metrics, status="INITIAL_BATCH_PASS", run_id=work.name, data_snapshot_hash=key,
                        parser_code_hashes=authority["executed_code_hashes"], files=files, members=members,
                        source_snapshot_complete=True, source_rows_parsed_this_operation=total,
                        production_eligible_endpoints=0, not_production_target_data=True,
                        historical_station_validity="NOT_VERIFIED", calendar_window_complete="NOT_VERIFIED",
                        provider_timezone_verified=False, timestamp_policy_basis="OWNER_APPROVED_PROVISIONAL",
                        policies=pipeline.POLICIES, proof="FRESH_PINNED_SOURCE_ALL_FIELDS_AND_OUTCOMES",
                        verifier_sha256=digest(Path(__file__), guard.check),
                        sources=[{"source_month": spec.source_month, "zip_sha256": spec.sha256, "source_url": spec.source_url}])
        from src.v2.data.verification import checkpoint_outputs
        state['output_descriptor_sha256'] = checkpoint_outputs(work,manifest,guard.check)
        save_json(state_path,state)
        manifest["verification"] = pipeline._verify_manifest(work, manifest, guard.check)
        for name, value in {**hashes, **receipts}.items():
            if digest(Path(name), guard.check) != value:
                raise ValueError("preserved evidence changed during verification")
        save_json(work / "candidate_manifest.json", manifest)
        state.update(status="PENDING_CACHE_CHECK", data_snapshot_hash=key,
                     candidate_manifest_sha256=digest(work / "candidate_manifest.json", guard.check),
                     elapsed_seconds=prior+guard.measurements()["runtime_seconds"])
        save_json(state_path, state)
        cache = verify_candidate_cache(work, guard.check)
        guard.check()
        save_json(accepted / "manifest.json", manifest)
        state.update(status="COMPLETE", cache_reuse_verified=True,
                     accepted_manifest_sha256=digest(accepted / "manifest.json", guard.check),
                     elapsed_seconds=prior+guard.measurements()["runtime_seconds"])
        save_json(state_path, state)
        return dict(metrics, status="FRESH_SOURCE_INITIAL_BATCH_PASS", members=members, quality_rows=cache["quality_rows"],
                    source_csv_rows_parsed=total, additional_reserved_rows=state["additional_reserved_rows"],
                    reserved_rows=state["reserved_rows"], cache_reuse=cache, resources=guard.measurements(),
                    accounting=state, manifest_sha256=state["accepted_manifest_sha256"], prior_receipts_unchanged=True)
    except BaseException as exc:
        state.update(status="FAILED_NO_RETRY", error=type(exc).__name__+": "+str(exc))
        if guard:
            state["elapsed_seconds"] = prior+guard.measurements()["runtime_seconds"]
        if state_path.with_suffix(".json.pending").exists():
            save_json(work / "failure_closure.json", state)
        else:
            save_json(state_path, state)
        raise
    finally:
        if guard:
            guard.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-approved-april-stream", action="store_true", required=True)
    parser.parse_args()
    from src.v2.cli import ROOT, load_registry

    authority = json.loads((ROOT / "artifacts/v2/ingest/fresh_verification_authorization.json").read_text())
    if (authority["scope"] != "APRIL_FRESH_SOURCE_ONE_ATTEMPT_V1" or not authority["owner_approved"]
            or authority["additional_rows"] != 3864000 or authority["cumulative_row_ceiling"] != 7728000):
        raise ValueError("fresh stream lacks the exact approved row grant")
    for name, value in authority["execution_code_hashes"].items():
        if digest(ROOT / name, lambda: None) != value:
            raise ValueError("fresh verification code differs from pinned grant")
    specs, failed, limits = load_registry(ROOT / "configs/v2/sources.json", ["2026-04"])
    closure = json.loads((ROOT / "artifacts/v2/ingest/recovery_closure.json").read_text())
    old = json.loads((failed / "accounting.json").read_text())
    if (authority["prior_reserved_rows"] != old["reserved_rows"]
            or authority["prior_reserved_rows"] != closure["rows"]["reserved"]
            or authority["prior_elapsed_seconds"] != closure["clock"]["cumulative_charged_or_reserved_seconds"]
            or authority["prior_elapsed_seconds"] != old["elapsed_seconds"]
                + closure["clock"]["prior_cache_audit_reserved_seconds"]
                + closure["clock"]["recovery_runtime_conservative_upper_charge_seconds"]
            or closure["session"]["exit_code"] != 1):
        raise ValueError("prior failed/interrupted accounting does not reconcile")
    authority["executed_ingest_path"] = str(ROOT / authority["executed_ingest_path"])
    result = verify_fresh(specs[0], failed, ROOT / "data/v2/stage1/april_fresh_verify_1", authority, limits)
    save_json(ROOT / "artifacts/v2/ingest/fresh_verification_result.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
