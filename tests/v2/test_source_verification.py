"""Fresh-source proof must authenticate candidates without resetting failed debt."""

import json
from dataclasses import asdict
from pathlib import Path

import pytest

from scripts.stage0_audit import digest as guarded_digest
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data import ingest as pipeline


def digest(path):
    return guarded_digest(path, lambda: None)


@pytest.fixture
def fresh_candidate(archive_factory, trip, tmp_path, monkeypatch, request):
    rows = [trip, dict(trip, ride_id="second", start_station_id=""),
            dict(trip, ride_id="third", end_station_id=""), dict(trip, ride_id="fourth")]
    members = [(f"part-{i}.csv", [row]) for i, row in enumerate(rows)]
    if getattr(request, "param", None) == "duplicates":
        members = [("part-0.csv", [trip, trip]), ("part-1.csv", [dict(trip, ride_id="conflict")]),
                   ("part-2.csv", [dict(trip, ride_id="conflict", end_station_id="")]),
                   ("part-3.csv", [dict(trip, ride_id=""), dict(trip, ride_id="", start_station_id="")])]
    spec = ArchiveSpec.from_dict(archive_factory(members))
    failed = tmp_path / "failed"
    with monkeypatch.context() as patch:
        patch.setattr(pipeline, "_verify_manifest", lambda *a: (_ for _ in ()).throw(RuntimeError("injected")))
        with pytest.raises(RuntimeError, match="injected"):
            pipeline.ingest([spec], failed, Limits(batch_size=2))
    original = tmp_path / "executed.py"
    original.write_bytes(Path(pipeline.__file__).read_bytes())
    old = json.loads((failed / "accounting.json").read_text())
    authority = {"executed_ingest_path": str(original), "executed_code_hashes": pipeline.code_hashes(),
                 "prior_receipts": {str(failed / "accounting.json"): digest(failed / "accounting.json")},
                 "prior_reserved_rows": old["reserved_rows"], "prior_elapsed_seconds": old["elapsed_seconds"],
                 "additional_rows": old["reserved_rows"], "cumulative_row_ceiling": old["reserved_rows"] * 2,
                 "original_limits": asdict(Limits(batch_size=2))}
    return spec, failed, authority


def test_fresh_proof_all_members_and_zero_reparse_cache(fresh_candidate, tmp_path, monkeypatch):
    from src.v2.data.source_verify import verify_fresh

    spec, failed, grant = fresh_candidate
    original_verify = pipeline._verify_manifest
    def verify_with_descriptor(work, manifest, guard):
        if 'verification' not in manifest:
            assert json.loads((work/'output_descriptor.json').read_text()) == manifest
        return original_verify(work,manifest,guard)
    monkeypatch.setattr(pipeline,'_verify_manifest',verify_with_descriptor)
    before = {str(p): digest(p) for p in failed.rglob("*") if p.is_file()}
    result = verify_fresh(spec, failed, tmp_path / "fresh", grant, Limits(batch_size=2))
    assert result["status"] == "FRESH_SOURCE_INITIAL_BATCH_PASS"
    assert result["parsed_rows"] == result["canonical_rows"] == 4
    assert len(result["members"]) == 4 and all(m["eof"] for m in result["members"])
    assert result["additional_reserved_rows"] == 8
    assert result["reserved_rows"] == grant["prior_reserved_rows"] + 8
    assert result["cache_reuse"]["source_rows_parsed_this_operation"] == 0
    assert result["quality_rows"] == 8
    summary = {(r["direction"], r["identity_status"]): r["endpoints"] for r in result["endpoint_summary"]}
    assert summary[("departures", "MISSING_STATION_ID")] == 1
    assert summary[("arrivals", "MISSING_STATION_ID")] == 1
    assert {str(p): digest(p) for p in failed.rglob("*") if p.is_file()} == before
    with pytest.raises(FileExistsError):
        verify_fresh(spec, failed, tmp_path / "fresh", grant, Limits(batch_size=2))


@pytest.mark.parametrize("damage", ["typed", "quality", "receipt", "row_budget", "clock", "zip", "cache"])
def test_fresh_proof_fails_closed(fresh_candidate, tmp_path, monkeypatch, damage):
    from src.v2.data import source_verify
    import pyarrow as pa
    import pyarrow.parquet as pq

    spec, failed, grant = fresh_candidate
    if damage in {"typed", "quality"}:
        path = failed / ("staging/source-000.parquet" if damage == "typed" else "accepted/quality.parquet")
        table = pq.ParquetFile(path).read()
        name = "duration_seconds" if damage == "typed" else "raw_station_id"
        values = pa.array([999.] * table.num_rows) if damage == "typed" else pa.array(["invented"] * table.num_rows)
        pq.write_table(table.set_column(table.schema.get_field_index(name), name, values), path)
    elif damage == "receipt":
        grant["prior_receipts"] = {str(failed / "accounting.json"): "f" * 64}
    elif damage == "row_budget":
        grant["additional_rows"] = 2
    elif damage == "clock":
        grant["prior_elapsed_seconds"] = 3600
    elif damage == "zip":
        with spec.path.open("ab") as output:
            output.write(b"changed")
    else:
        monkeypatch.setattr(source_verify, "verify_candidate_cache", lambda *a: (_ for _ in ()).throw(RuntimeError("cache failure")))
    destination = tmp_path / "fresh"
    with pytest.raises((ValueError, RuntimeError)):
        source_verify.verify_fresh(spec, failed, destination, grant, Limits(batch_size=2))
    assert not (destination / "accepted/manifest.json").exists()
    state = json.loads((destination / "accounting.json").read_text())
    assert state["status"] == "FAILED_NO_RETRY"
    assert state["reserved_rows"] >= grant["prior_reserved_rows"]


@pytest.mark.parametrize("fresh_candidate", ["duplicates"], indirect=True)
def test_duplicate_conflict_and_missing_id_reconciliation(fresh_candidate, tmp_path):
    from src.v2.data.source_verify import verify_fresh

    spec, failed, grant = fresh_candidate
    result = verify_fresh(spec, failed, tmp_path / "fresh", grant, Limits(batch_size=2))
    assert result["parsed_rows"] == 6
    assert result["row_outcomes"] == {"CANONICAL": 1, "EXACT_DUPLICATE": 1,
                                      "CONFLICTING_RIDE_ID": 2, "MISSING_RIDE_ID": 2}
    assert result["conflicting_ride_ids"] == 1 and result["quality_rows"] == 12


def test_abrupt_cache_exit_has_no_accepted_manifest(fresh_candidate, tmp_path):
    import subprocess
    import sys

    spec, failed, grant = fresh_candidate
    raw = asdict(spec)
    raw["path"] = str(raw["path"])
    inputs = tmp_path / "inputs.json"
    destination = tmp_path / "abrupt"
    inputs.write_text(json.dumps(dict(spec=raw, failed=str(failed), grant=grant, work=str(destination))))
    script = """import json,os,sys
from pathlib import Path
from src.v2.contracts.archive import ArchiveSpec,Limits
from src.v2.data import source_verify
d=json.loads(Path(sys.argv[1]).read_text())
def stop(*a): os._exit(91)
source_verify.verify_candidate_cache=stop
source_verify.verify_fresh(ArchiveSpec.from_dict(d['spec']),d['failed'],d['work'],d['grant'],Limits(batch_size=2))
"""
    result = subprocess.run([sys.executable, "-B", "-c", script, str(inputs)], timeout=30, capture_output=True)
    assert result.returncode == 91, result.stderr.decode()
    assert json.loads((destination / "accounting.json").read_text())["status"] == "PENDING_CACHE_CHECK"
    assert not (destination / "accepted/manifest.json").exists()


@pytest.mark.parametrize('fresh_candidate', ['duplicates'], indirect=True)
def test_range_checkpoints_resume_exact_outcomes_and_reject_wrong_scope(fresh_candidate, tmp_path):
    from src.v2.data.source_verify import reconcile
    from scripts.stage0_snapshot import save_json

    spec, failed, _ = fresh_candidate
    work = tmp_path/'ranges'
    work.mkdir()
    inputs = [dict(path=str(failed/'staging/source-000.parquet'))]
    scope = dict(source='synthetic-authenticated-input', code='verifier-v2')
    saved = []
    def interrupt_after_first(value):
        save_json(work/'progress.json', value)
        saved.append(value)
        raise RuntimeError('interrupted after durable range')
    with pytest.raises(RuntimeError, match='durable range'):
        reconcile(spec, failed, work, 6, lambda:None, source_paths=[i['path'] for i in inputs],
            batch_size=2, checkpoint_scope=scope, on_range=interrupt_after_first)
    progress = json.loads((work/'progress.json').read_text())
    assert progress['ranges']==[dict(lower=1,upper=2,outcomes={'CANONICAL':1,'EXACT_DUPLICATE':1})]
    result = reconcile(spec, failed, work, 6, lambda:None, source_paths=[i['path'] for i in inputs],
        batch_size=2, checkpoint_scope=scope, progress=progress, on_range=saved.append)
    assert result['row_outcomes']=={'CANONICAL':1,'EXACT_DUPLICATE':1,'CONFLICTING_RIDE_ID':2,'MISSING_RIDE_ID':2}
    assert [r['upper'] for r in saved[-1]['ranges']]==[2,4,6]
    with pytest.raises(ValueError, match='range checkpoint'):
        reconcile(spec, failed, work, 6, lambda:None, source_paths=[i['path'] for i in inputs],
            batch_size=2, checkpoint_scope={'code':'changed'}, progress=progress)
    progress['ranges'][0]['upper']=3
    with pytest.raises(ValueError, match='range checkpoint'):
        reconcile(spec, failed, work, 6, lambda:None, source_paths=[i['path'] for i in inputs],
            batch_size=2, checkpoint_scope=scope, progress=progress)
