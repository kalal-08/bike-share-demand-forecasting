"""Verification-only recovery must authenticate retained data, never rebuild it."""

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest


@pytest.fixture
def retained_candidate(archive_factory, trip, tmp_path, monkeypatch):
    import src.v2.data.ingest as pipeline
    from src.v2.contracts.archive import ArchiveSpec, Limits

    raw = archive_factory([("part.csv", [trip, dict(trip, ride_id="ride-2", start_station_name="Café")])])
    spec = ArchiveSpec.from_dict(raw)
    failed = tmp_path / "failed"
    with monkeypatch.context() as patch:
        def interrupt(*args):
            raise RuntimeError("injected final verification failure")
        patch.setattr(pipeline, "_verify_manifest", interrupt)
        with pytest.raises(RuntimeError, match="injected"):
            pipeline.ingest([spec], failed, Limits(batch_size=2))
    reference = tmp_path / "reference.sqlite"
    db = sqlite3.connect(reference)
    db.execute("CREATE TABLE rides(ride TEXT PRIMARY KEY,fingerprint BLOB,member TEXT,row_number INTEGER)")
    for ordinal, row in enumerate([trip, dict(trip, ride_id="ride-2", start_station_name="Café")], 1):
        fingerprint = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).digest()
        db.execute("INSERT INTO rides VALUES (?,?,?,?)", (row["ride_id"], fingerprint, "part.csv", ordinal))
    db.commit()
    db.close()
    code = Path(pipeline.__file__).read_bytes()
    original = tmp_path / "executed_ingest.py"
    original.write_bytes(code)
    authority = {"executed_code_hashes": pipeline.code_hashes(),
                 "executed_ingest_path": str(original), "prior_audit_seconds": 0,
                 "reference_ledger_sha256": hashlib.sha256(reference.read_bytes()).hexdigest(),
                 "reference_members": [{"member": "part.csv", "parsed_rows": 2,
                                        "sha256": spec.members[0].sha256}],
                 "reference_rows": 2,
                 "failed_accounting_sha256": hashlib.sha256((failed / "accounting.json").read_bytes()).hexdigest()}
    return spec, failed, reference, authority


def test_recovery_authenticates_original_rows_and_reuses_without_csv_decode(retained_candidate, tmp_path, monkeypatch):
    from src.v2.data import recovery
    from src.v2.contracts.archive import Limits

    spec, failed, reference, authority = retained_candidate
    original_verify = recovery.pipeline._verify_manifest
    def verify_with_descriptor(work, manifest, guard):
        if 'verification' not in manifest:
            assert json.loads((work/'output_descriptor.json').read_text()) == manifest
        return original_verify(work,manifest,guard)
    monkeypatch.setattr(recovery.pipeline,'_verify_manifest',verify_with_descriptor)
    before = {p.relative_to(failed): p.read_bytes() for p in failed.rglob("*") if p.is_file()}
    def forbidden(*args, **kwargs):
        raise AssertionError("verification-only recovery decoded source CSV")
    monkeypatch.setattr("src.v2.data.zipstream.csv.DictReader", forbidden)
    result = recovery.recover(spec, failed, tmp_path / "recovered", reference, authority, Limits(batch_size=2))
    assert result["status"] == "RECOVERED_INITIAL_BATCH_PASS"
    assert result["parsed_rows"] == result["canonical_rows"] == 2
    assert result["quality_rows"] == 4 and result["source_csv_rows_parsed"] == 0
    assert result["reference_rows_verified"] == result["transformed_rows_verified"] == 2
    assert result["cache_reuse"]["cache_hit"] is True
    assert result["cache_reuse"]["source_rows_parsed_this_operation"] == 0
    assert result["reserved_rows"] == 4
    assert {p.relative_to(failed): p.read_bytes() for p in failed.rglob("*") if p.is_file()} == before
    with pytest.raises(FileExistsError):
        recovery.recover(spec, failed, tmp_path / "recovered", reference, authority, Limits(batch_size=2))


@pytest.mark.parametrize("damage", ["reference", "reference_pin_missing", "typed_value", "quality_value", "replay_null", "accounting", "recipe"])
def test_recovery_fails_closed_on_integrity_or_provenance_mismatch(retained_candidate, tmp_path, damage):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from src.v2.data import recovery
    from src.v2.contracts.archive import Limits

    spec, failed, reference, authority = retained_candidate
    if damage == "reference":
        db = sqlite3.connect(reference)
        db.execute("UPDATE rides SET fingerprint=? WHERE ride='ride-2'", (b"x" * 32,))
        db.commit()
        db.close()
    elif damage == "reference_pin_missing":
        authority.pop("reference_ledger_sha256")
    elif damage in {"typed_value", "quality_value", "replay_null"}:
        path = failed / ("staging/source-000.parquet" if damage == "typed_value" else "accepted/quality.parquet")
        table = pq.ParquetFile(path).read()
        name = "duration_seconds" if damage == "typed_value" else "replay_eligible" if damage == "replay_null" else "raw_station_id"
        kind = pa.float64() if damage == "typed_value" else pa.bool_() if damage == "replay_null" else pa.string()
        table = table.set_column(table.schema.get_field_index(name), name,
                                 pa.array([999.0 if damage == "typed_value" else None if damage == "replay_null" else "invented"] * table.num_rows, type=kind))
        pq.write_table(table, path)
    elif damage == "accounting":
        (failed / "accounting.json").write_text("{}")
    else:
        authority["executed_code_hashes"] = dict(authority["executed_code_hashes"], **{"src/v2/data/canonical.py": "f" * 64})
    destination = tmp_path / "recovered"
    with pytest.raises((ValueError, RuntimeError)):
        recovery.recover(spec, failed, destination, reference, authority, Limits(batch_size=2))
    assert not (destination / "accepted/manifest.json").exists()


@pytest.mark.parametrize("stage", ["publication", "cache_reuse"])
def test_recovery_publication_or_cache_failure_cannot_accept_data(retained_candidate, tmp_path, monkeypatch, stage):
    from src.v2.data import recovery
    from src.v2.data.ingest import verify_ingest
    from src.v2.contracts.archive import Limits

    spec, failed, reference, authority = retained_candidate
    original = recovery.save_json
    if stage == "publication":
        def fail_publication(path, value, **kwargs):
            if path.name == "manifest.json":
                raise PermissionError("injected sharing failure")
            return original(path, value, **kwargs)
        monkeypatch.setattr(recovery, "save_json", fail_publication)
    else:
        def fail_cache(*args):
            raise RuntimeError("injected cache verification failure")
        monkeypatch.setattr(recovery, "verify_candidate_cache", fail_cache)
    destination = tmp_path / "recovered"
    with pytest.raises((PermissionError, RuntimeError)):
        recovery.recover(spec, failed, destination, reference, authority, Limits(batch_size=2))
    assert json.loads((destination / "accounting.json").read_text())["status"] == "FAILED_NO_RETRY"
    with pytest.raises(ValueError, match="manifest|accounting"):
        verify_ingest(destination, lambda: None)


def test_abrupt_stop_during_cache_check_never_leaves_accepted_artifacts(retained_candidate, tmp_path):
    import subprocess
    import sys
    from dataclasses import asdict

    spec, failed, reference, authority = retained_candidate
    raw = asdict(spec)
    raw["path"] = str(raw["path"])
    inputs = tmp_path / "inputs.json"
    destination = tmp_path / "abrupt"
    inputs.write_text(json.dumps({"spec": raw, "failed": str(failed), "reference": str(reference),
                                 "authority": authority, "destination": str(destination)}))
    script = """import json,os,sys
from pathlib import Path
from src.v2.contracts.archive import ArchiveSpec,Limits
from src.v2.data import recovery
data=json.loads(Path(sys.argv[1]).read_text())
def stop(*args): os._exit(91)
recovery.verify_candidate_cache=stop
recovery.recover(ArchiveSpec.from_dict(data['spec']),data['failed'],data['destination'],data['reference'],data['authority'],Limits(batch_size=2))
"""
    result = subprocess.run([sys.executable, "-B", "-c", script, str(inputs)], timeout=30, capture_output=True)
    assert result.returncode == 91, result.stderr.decode()
    assert json.loads((destination / "accounting.json").read_text())["status"] != "COMPLETE"
    assert not (destination / "accepted/manifest.json").exists()
