import dataclasses
import json
from pathlib import Path

import duckdb
import pytest


def run_fixture(raw, work, **kwargs):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.ingest import ingest

    specs = [ArchiveSpec.from_dict(x) for x in raw]
    return ingest(specs, work, Limits(batch_size=2), **kwargs)


def test_all_conflicting_variants_are_removed_and_occurrences_reconcile(archive_factory, trip, tmp_path):
    from src.v2.data.ingest import verify_ingest

    raw = archive_factory([("a.csv", [trip, trip]), ("b.csv", [
        dict(trip, ended_at="2026-04-15 09:00:00"), dict(trip, ride_id="ride-2"),
        dict(trip, ride_id=""), dict(trip, ride_id="ride-3", ended_at=trip["started_at"]),
    ])])
    result = run_fixture([raw], tmp_path / "run")
    assert result["row_outcomes"] == {"CANONICAL": 1, "CONFLICTING_RIDE_ID": 3,
                                      "MISSING_RIDE_ID": 1, "QUARANTINED": 1}
    assert result["parsed_rows"] == 6 and result["canonical_rows"] == 1
    assert result["duplicate_intersections"]["exact_content_duplicates_inside_conflicts"] == 1
    assert result["duplicate_intersections"]["conflicting_ride_ids"] == 1
    assert verify_ingest(tmp_path / "run", lambda: None)["status"] == "PASS"
    db = duckdb.connect()
    rows = db.execute("SELECT ride_id_raw FROM read_parquet(?)", [str(tmp_path / "run" / "accepted" / "source_month=2026-04" / "canonical.parquet")]).fetchall()
    assert rows == [("ride-2",)]
    assert db.execute("SELECT count(*) FROM read_parquet(?)", [str(tmp_path / "run" / "accepted" / "quality.parquet")]).fetchone()[0] == 12
    db.close()


def test_exact_duplicates_cross_members_and_months_keep_occurrence_lineage(archive_factory, trip, tmp_path):
    april = archive_factory([("a.csv", [trip]), ("b.csv", [trip])])
    may = archive_factory([("may.csv", [trip])], month="2026-05", filename="may.zip")
    result = run_fixture([april, may], tmp_path / "run")
    assert result["row_outcomes"] == {"CANONICAL": 1, "EXACT_DUPLICATE": 2}
    assert len(result["members"]) == 3
    assert result["canonical_rows"] == 1
    assert result["calendar_window_complete"] == "NOT_VERIFIED"


def test_cache_hit_verifies_outputs_without_decoding_source_again(archive_factory, trip, tmp_path, monkeypatch):
    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    first = run_fixture([raw], work)
    manifest_before = (work / "accepted" / "manifest.json").read_bytes()
    def forbidden(*args, **kwargs):
        raise AssertionError("cache hit tried to parse source")
    monkeypatch.setattr("src.v2.data.zipstream.csv.DictReader", forbidden)
    second = run_fixture([raw], work)
    assert second["cache_hit"] and second["source_rows_parsed_this_operation"] == 0
    assert first["data_snapshot_hash"] == second["data_snapshot_hash"]
    assert second["reserved_rows"] == first["reserved_rows"]
    assert (work / "accepted" / "manifest.json").read_bytes() == manifest_before


def test_cache_rejects_tampered_outputs(archive_factory, trip, tmp_path):
    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    run_fixture([raw], work)
    path = work / "accepted" / "quality.parquet"
    with path.open("ab") as stream:
        stream.write(b"tampered")
    with pytest.raises(ValueError, match="hash|size"):
        run_fixture([raw], work)


def test_policy_changes_do_not_reuse_incompatible_parsed_cache(archive_factory, trip, tmp_path):
    from src.v2.contracts.archive import ArchiveSpec
    from src.v2.data.ingest import snapshot_key

    raw = archive_factory([("part.csv", [trip])])
    spec = ArchiveSpec.from_dict(raw)
    key = snapshot_key([spec])
    for field in ("parser_version", "schema_version", "timezone_policy_version", "quality_policy_version"):
        assert snapshot_key([spec], {field: "CHANGED"}) != key
    assert snapshot_key([spec], {"station_mapping_hash": "CHANGED", "target_definition_version": "CHANGED"}) == key
    run_fixture([raw], tmp_path / "run")
    with pytest.raises(ValueError, match="policy|snapshot"):
        run_fixture([raw], tmp_path / "run", policies={"quality_policy_version": "CHANGED"})


def test_publication_failure_leaves_no_accepted_manifest_or_automatic_retry(archive_factory, trip, tmp_path, monkeypatch):
    import src.v2.data.ingest as pipeline

    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    original = pipeline.save_json
    def fail_publication(path, value, **kwargs):
        if path.name == "manifest.json":
            raise PermissionError("injected publication sharing failure")
        return original(path, value, **kwargs)
    monkeypatch.setattr(pipeline, "save_json", fail_publication)
    with pytest.raises(PermissionError):
        run_fixture([raw], work)
    assert not (work / "accepted" / "manifest.json").exists()
    state = json.loads((work / "accounting.json").read_text())
    assert state["status"] == "FAILED_NO_RETRY" and state["reserved_rows"] > 0
    with pytest.raises(ValueError, match="retry|closed|failed"):
        run_fixture([raw], work)


def test_stale_writer_and_corrupt_accounting_are_not_overwritten(archive_factory, trip, tmp_path):
    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    work.mkdir()
    (work / "writer.lock").write_text("other writer")
    with pytest.raises(FileExistsError):
        run_fixture([raw], work)
    assert (work / "writer.lock").read_text() == "other writer"
    (work / "writer.lock").unlink()
    (work / "accounting.json").write_text("broken")
    with pytest.raises(ValueError):
        run_fixture([raw], work)
    assert (work / "accounting.json").read_text() == "broken"


def test_budget_is_durable_before_decoding_and_never_refunded(archive_factory, trip, tmp_path):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.ingest import ingest

    raw = archive_factory([("part.csv", [trip, trip, trip])])
    work = tmp_path / "run"
    with pytest.raises(RuntimeError, match="row"):
        ingest([ArchiveSpec.from_dict(raw)], work, dataclasses.replace(Limits(), max_rows=2, batch_size=2))
    state = json.loads((work / "accounting.json").read_text())
    assert state["reserved_rows"] == 2 and state["status"] == "FAILED_NO_RETRY"
    assert not (work / "accepted" / "manifest.json").exists()


def test_unknown_endpoint_ledger_and_production_nulls(archive_factory, trip, tmp_path):
    raw = archive_factory([("part.csv", [dict(trip, start_station_id=""),
                                         dict(trip, ride_id="r2", end_station_id="")])])
    result = run_fixture([raw], tmp_path / "run")
    assert result["canonical_rows"] == 2
    assert result["production_eligible_endpoints"] == 0
    summary = {(x["direction"], x["identity_status"]): x["endpoints"] for x in result["endpoint_summary"]}
    assert summary == {("departures", "MISSING_STATION_ID"): 1,
                       ("departures", "HISTORICAL_VALIDITY_UNVERIFIED"): 1,
                       ("arrivals", "MISSING_STATION_ID"): 1,
                       ("arrivals", "HISTORICAL_VALIDITY_UNVERIFIED"): 1}
    assert all(x["denominator"] == 2 and x["rate"] == 0.5 for x in result["endpoint_summary"])


def test_incorrect_output_reconciliation_is_rejected_before_publication(archive_factory, trip, tmp_path, monkeypatch):
    import pyarrow.parquet as pq
    import src.v2.data.ingest as pipeline

    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    original = pipeline.finalize
    def lose_endpoint(*args, **kwargs):
        metrics = original(*args, **kwargs)
        path = args[2] / "quality.parquet"
        table = pq.read_table(path).slice(0, 1)
        pq.write_table(table, path)
        return metrics
    monkeypatch.setattr(pipeline, "finalize", lose_endpoint)
    with pytest.raises(ValueError, match="accounting"):
        run_fixture([raw], work)
    assert not (work / "accepted" / "manifest.json").exists()


def test_cache_manifest_has_an_independent_durable_hash_anchor(archive_factory, trip, tmp_path):
    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    run_fixture([raw], work)
    manifest = work / "accepted/manifest.json"
    content = json.loads(manifest.read_text())
    content["calendar_window_complete"] = "PASS"
    manifest.write_text(json.dumps(content))
    with pytest.raises(ValueError, match="manifest|hash"):
        run_fixture([raw], work)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), True, -1])
def test_corrupt_elapsed_budget_is_preserved_without_processing(archive_factory, trip, tmp_path, value):
    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    run_fixture([raw], work)
    path = work / "accounting.json"
    state = json.loads(path.read_text())
    state["elapsed_seconds"] = value
    payload = json.dumps(state)
    path.write_text(payload)
    with pytest.raises(ValueError, match="accounting"):
        run_fixture([raw], work)
    assert path.read_text() == payload


def test_low_available_ram_stops_before_any_source_read(archive_factory, trip, tmp_path, monkeypatch):
    from types import SimpleNamespace
    import psutil

    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    monkeypatch.setattr(psutil, "virtual_memory", lambda: SimpleNamespace(available=1))
    with pytest.raises(RuntimeError, match="RAM"):
        run_fixture([raw], work)
    assert not (work / "accounting.json").exists()
    assert not list(work.rglob("*.parquet"))


def test_physical_parquet_types_and_fresh_rebuild_are_reproducible(archive_factory, trip, tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    raw = archive_factory([("part.csv", [trip])])
    first = run_fixture([raw], tmp_path / "first")
    second = run_fixture([raw], tmp_path / "second")
    assert first["logical_content_sha256"] == second["logical_content_sha256"]
    assert first["row_outcomes"] == second["row_outcomes"] == {"CANONICAL": 1}
    assert first["verification"]["arrow_canonical_rows"] == 1
    assert first["verification"]["independent_timestamp_samples"] == 1
    schema = pq.read_schema(tmp_path / "first/accepted/source_month=2026-04/canonical.parquet")
    assert schema.field("started_at_utc").type == pa.timestamp("us", tz="UTC")
    assert schema.field("start_station_raw").type == pa.string()
    assert schema.field("production_departure_eligible").type == pa.bool_()


@pytest.mark.parametrize("damage", ["canonical", "quality"])
def test_count_preserving_corruption_cannot_hide_lost_provenance(archive_factory, trip, tmp_path, monkeypatch, damage):
    import pyarrow as pa
    import pyarrow.parquet as pq
    import src.v2.data.ingest as pipeline

    raw = archive_factory([("part.csv", [trip, dict(trip, ride_id="r2")])])
    work = tmp_path / "run"
    original = pipeline.finalize
    def duplicate_one(*args, **kwargs):
        metrics = original(*args, **kwargs)
        relative = "quality.parquet" if damage == "quality" else "source_month=2026-04/canonical.parquet"
        path = args[2] / relative
        table = pq.ParquetFile(path).read()
        damaged = pa.concat_tables([table.slice(0, 1)] * table.num_rows)
        pq.write_table(damaged, path)
        return metrics
    monkeypatch.setattr(pipeline, "finalize", duplicate_one)
    with pytest.raises(ValueError, match="provenance|direction|unique"):
        run_fixture([raw], work)
    assert not (work / "accepted/manifest.json").exists()


def test_utc_buckets_do_not_follow_half_hour_session_timezone(archive_factory, trip, tmp_path, monkeypatch):
    import pyarrow.parquet as pq

    original = duckdb.connect
    def half_hour_session(*args, **kwargs):
        db = original(*args, **kwargs)
        db.execute("SET TimeZone='Asia/Calcutta'")
        return db
    monkeypatch.setattr(duckdb, "connect", half_hour_session)
    raw = archive_factory([("part.csv", [trip])])
    run_fixture([raw], tmp_path / "run")
    table = pq.ParquetFile(tmp_path / "run/accepted/quality.parquet").read()
    departure = next(x for x in table.to_pylist() if x["direction"] == "departures")
    assert departure["time_bucket_utc"].isoformat() == "2026-04-15T12:00:00+00:00"


@pytest.mark.parametrize("damage", ["manifest", "accounting"])
def test_public_verifier_refuses_uncommitted_or_changed_manifests(archive_factory, trip, tmp_path, damage):
    from src.v2.data.ingest import verify_ingest

    raw = archive_factory([("part.csv", [trip])])
    work = tmp_path / "run"
    run_fixture([raw], work)
    path = work / ("accepted/manifest.json" if damage == "manifest" else "accounting.json")
    content = json.loads(path.read_text())
    content["status"] = "INITIAL_BATCH_PASS" if damage == "manifest" else "FAILED_NO_RETRY"
    content["injected"] = True
    path.write_text(json.dumps(content))
    with pytest.raises(ValueError, match="manifest|accounting"):
        verify_ingest(work, lambda: None)


def test_canonical_and_quarantine_partitions_cannot_be_swapped(archive_factory, trip, tmp_path, monkeypatch):
    import pyarrow.parquet as pq
    import src.v2.data.ingest as pipeline

    raw = archive_factory([("part.csv", [trip, dict(trip, ride_id="bad", ended_at=trip["started_at"])])])
    original = pipeline.finalize
    def swap(*args, **kwargs):
        result = original(*args, **kwargs)
        canonical = args[2] / "source_month=2026-04/canonical.parquet"
        quarantine = args[2] / "quarantine.parquet"
        a, b = pq.ParquetFile(canonical).read(), pq.ParquetFile(quarantine).read()
        pq.write_table(b, canonical)
        pq.write_table(a, quarantine)
        return result
    monkeypatch.setattr(pipeline, "finalize", swap)
    with pytest.raises(ValueError, match="partition"):
        run_fixture([raw], tmp_path / "run")


def test_exact_provenance_check_fits_a_small_memory_and_spill_budget(tmp_path):
    from src.v2.data.ingest import check_provenance

    db = duckdb.connect(str(tmp_path / "synthetic.duckdb"), config={"threads": 1})
    try:
        # Wide, high-cardinality provenance reproduces the hash-build pressure
        # without reading real trips or requiring a multi-million-row fixture.
        db.execute("""CREATE TABLE v_occurrences AS SELECT i+1 AS record_index,
          '2026-04' AS source_month,sha256(i::VARCHAR) AS source_manifest_id,
          sha256((i+1)::VARCHAR) AS source_member,sha256((i+2)::VARCHAR) AS source_member_sha256,
          i+1 AS source_row_number,'CANONICAL' AS row_outcome,
          sha256((i+3)::VARCHAR) AS content_sha256 FROM range(40000) t(i)""")
        db.execute("CREATE TABLE v_retained AS SELECT * FROM v_occurrences")
        db.execute("CREATE TABLE v_quality AS SELECT * FROM v_occurrences UNION ALL SELECT * FROM v_occurrences")
        db.execute("CHECKPOINT")
        db.execute("SET memory_limit='16MB'")
        db.execute("SET max_temp_directory_size='1MB'")
        check_provenance(db, 40000, lambda: None, batch_size=1000)
        db.execute("UPDATE v_quality SET source_member='wrong' WHERE record_index=34567")
        with pytest.raises(ValueError, match="provenance"):
            check_provenance(db, 40000, lambda: None, batch_size=1000)
    finally:
        db.close()
