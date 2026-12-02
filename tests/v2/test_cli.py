import dataclasses
import json
import shutil
from pathlib import Path

import pytest


def prepare_registry(tmp_path, archive_factory, trip):
    from src.v2.contracts.archive import Limits

    raw = archive_factory([(f"part{i}.csv", [dict(trip, ride_id=f"r{i}")]) for i in range(4)])
    path = tmp_path / "data/raw/202604-citibike-tripdata.zip"
    path.parent.mkdir(parents=True)
    shutil.copyfile(raw["path"], path)
    raw["path"] = path.relative_to(tmp_path).as_posix()
    evidence = tmp_path / "artifacts/v2/stage0/zip_member_manifest.jsonl"
    evidence.parent.mkdir(parents=True)
    evidence.write_text("\n".join(json.dumps({"source_month": "2026-04", "zip_sha256": raw["sha256"],
                                             "member_path": m["name"], "size_bytes": m["size_bytes"],
                                             "member_sha256": m["sha256"], "header": m["header"]}) for m in raw["members"]))
    config = {"authorization": "STAGE1_CACHED_APRIL_INITIAL_V1", "workspace": "data/v2/stage1/april_initial",
              "archives": [raw], "limits": dataclasses.asdict(Limits())}
    config_path = tmp_path / "sources.json"
    config_path.write_text(json.dumps(config))
    return config_path, config


def test_source_audit_is_metadata_only_and_charged(tmp_path, archive_factory, trip, monkeypatch, capsys):
    import src.v2.cli as cli

    config, _ = prepare_registry(tmp_path, archive_factory, trip)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    assert cli.main(["source-audit", "--config", str(config)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "SOURCE_METADATA_AUDIT_ONLY" and report["reserved_rows"] == 0
    assert report["source_processing_seconds"] >= 2
    assert not list((tmp_path / "data/v2/stage1").rglob("*.parquet"))


@pytest.mark.parametrize("change", ["month", "path", "budget", "sourcehash"])
def test_cli_cannot_expand_authorized_source_or_budgets(tmp_path, archive_factory, trip, monkeypatch, capsys, change):
    import src.v2.cli as cli

    path, config = prepare_registry(tmp_path, archive_factory, trip)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    args = ["ingest", "--config", str(path)]
    if change == "month":
        args += ["--months", "2026-05"]
    elif change == "path":
        config["archives"][0]["path"] = "../../other.zip"
    elif change == "budget":
        config["limits"]["max_rows"] = 9_000_000
    else:
        config["archives"][0]["sha256"] = "0" * 64
    path.write_text(json.dumps(config))
    assert cli.main(args) == 2
    assert "error" in capsys.readouterr().err
    assert not (tmp_path / "data/v2/stage1/april_initial/accounting.json").exists()


def test_database_resource_failure_has_a_structured_nonzero_result(tmp_path, archive_factory, trip, monkeypatch, capsys):
    import duckdb
    import src.v2.cli as cli

    config, _ = prepare_registry(tmp_path, archive_factory, trip)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    def fail(*args, **kwargs):
        raise duckdb.OutOfMemoryException("synthetic internal spill exhausted")
    monkeypatch.setattr(cli, "ingest", fail)
    assert cli.main(["ingest", "--config", str(config)]) == 2
    report = json.loads(capsys.readouterr().err)
    assert report["error"] == "OutOfMemoryException"
def test_recovery_requires_explicit_opt_in_before_registry_access(monkeypatch):
    from src.v2 import cli

    def forbidden(*args):
        raise AssertionError("unauthorized recovery accessed the source registry")
    monkeypatch.setattr(cli, "load_registry", forbidden)
    assert cli.main(["recover-ingest"]) == 2


@pytest.fixture
def collection_receipts(tmp_path):
    from src.v2.data.collections import FORMAT
    from src.v2.data.ingest import POLICIES
    import hashlib

    private = tmp_path / 'data/v2/stage1'
    work = private / 'month'
    accepted = work / 'accepted'
    accepted.mkdir(parents=True)
    public = tmp_path / 'artifacts/v2/ingest'
    public.mkdir(parents=True)

    def pin(path):
        return dict(path=str(path), bytes=path.stat().st_size,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def save(path, value):
        path.write_text(json.dumps(value))
        return pin(path)

    # Opaque payloads deliberately make any accidental data-reader fallback fail.
    payload = work / 'source.parquet'
    identity = work / 'identity.sqlite'
    payload.write_bytes(b'not parquet')
    identity.write_bytes(b'not sqlite')
    gate = dict(path=str(work / 'budget.json'), authorization_sha256='a' * 64)
    proof = dict(source_month='2026-09', source_snapshot_complete=True, budget_gate=gate,
        canonical_inputs=[pin(payload)], members=[dict(eof=True, crc_status='PASS', parsed_rows=3)])
    manifest = dict(format=FORMAT, root=str(private), policies=POLICIES,
        source_month='2026-09', total_rows=3, parent=None, objects=proof['canonical_inputs'],
        identity=pin(identity), source_proof=save(work / 'source_proof.json', proof), budget_gate=gate)
    reference = save(accepted / 'manifest.json', manifest)
    save(work / 'accounting.json', dict(status='COMPLETE', accepted_manifest_sha256=reference['sha256']))
    save(work / 'budget.json', dict(status='COMPLETE', accepted_manifest_sha256=reference['sha256'],
        authorization_sha256=gate['authorization_sha256']))
    totals = dict(cumulative_reserved_rows=4)
    auth = save(work / 'authentication.json', dict(status='PASS', manifest=reference,
        source_csv_rows_parsed=0, before=totals, after=totals, authenticated_generations=1))
    evidence = dict(status='BATCH_3_PASS_SOURCE_SNAPSHOT_ONLY', final_manifest=reference,
        post_test_authentication=dict(proof=auth), totals=totals,
        accepted_unique_months=1, cumulative_rows=3, cumulative_outcomes=dict(CANONICAL=3))
    evidence_path = public / 'validation.json'
    evidence_ref = save(evidence_path, evidence)
    args = ['verify-ingest', '--manifest', reference['path'], '--manifest-sha256', reference['sha256'],
        '--evidence', str(evidence_path), '--evidence-sha256', evidence_ref['sha256']]
    return dict(root=tmp_path, work=work, payload=payload, reference=reference,
        evidence=evidence, evidence_path=evidence_path, save=save, args=args)


def test_collection_receipt_verification_never_enters_ingestion(collection_receipts, monkeypatch, capsys):
    import src.v2.cli as cli
    data = collection_receipts
    monkeypatch.setattr(cli, 'ROOT', data['root'])
    def forbidden(*args, **kwargs):
        raise AssertionError('source path must not run')
    monkeypatch.setattr(cli, 'ingest', forbidden)
    monkeypatch.setattr(cli, 'load_registry', forbidden)
    original = Path.read_bytes
    def json_only(path):
        if path.suffix in {'.parquet', '.sqlite'}:
            raise AssertionError('payload bytes must not be rehashed')
        return original(path)
    monkeypatch.setattr(Path, 'read_bytes', json_only)
    assert cli.main(data['args']) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['status'] == 'PASS_REUSED_COLLECTION_RECEIPTS'
    assert result['source_occurrences'] == 3
    assert result['payload_bytes_rehashed'] == result['source_csv_rows_parsed'] == 0
    assert result['production_eligible_counts'] == 'NULL'


@pytest.mark.parametrize('failure', ['manifest_pin', 'evidence_pin', 'incomplete',
    'payload_size', 'payload_time', 'population', 'scope', 'malformed', 'mixed_options',
    'budget_incomplete', 'resource_stop', 'proof_tamper', 'unsafe_evidence'])
def test_collection_receipts_fail_closed(collection_receipts, monkeypatch, capsys, failure):
    import os
    import src.v2.cli as cli
    data = collection_receipts
    monkeypatch.setattr(cli, 'ROOT', data['root'])
    args = list(data['args'])
    if failure == 'manifest_pin':
        args[4] = '0' * 64
    elif failure == 'evidence_pin':
        args[-1] = '0' * 64
    elif failure == 'incomplete':
        data['save'](data['work'] / 'accounting.json', dict(status='PENDING'))
    elif failure == 'payload_size':
        data['payload'].write_bytes(b'changed')
    elif failure == 'payload_time':
        os.utime(data['payload'], (2_000_000_000, 2_000_000_000))
    elif failure == 'budget_incomplete':
        data['save'](data['work'] / 'budget.json', dict(status='PENDING'))
    elif failure == 'resource_stop':
        data['save'](data['work'] / 'resource_stop.json', {})
    elif failure == 'proof_tamper':
        data['save'](data['work'] / 'source_proof.json', {})
    elif failure == 'unsafe_evidence':
        outside = data['root'] / 'outside.json'
        data['save'](outside, data['evidence'])
        args[6] = str(outside)
    elif failure in {'population', 'scope', 'malformed'}:
        evidence = dict(data['evidence'])
        if failure == 'population':
            evidence['cumulative_outcomes'] = dict(CANONICAL=2)
        elif failure == 'scope':
            evidence['final_manifest'] = dict(evidence['final_manifest'], sha256='0' * 64)
        else:
            del evidence['totals']
        args[-1] = data['save'](data['evidence_path'], evidence)['sha256']
    else:
        args += ['--months', '2026-09']
    assert cli.main(args) == 2
    assert 'error' in capsys.readouterr().err


