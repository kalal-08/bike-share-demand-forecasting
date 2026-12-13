"""Incremental collections must invalidate old conflicts without reparsing old ZIPs."""

import json
from pathlib import Path

import pytest

from scripts.stage0_audit import digest
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data.ingest import ingest, verify_ingest


def hashes(root):
    return {str(p): digest(p, lambda: None) for p in root.rglob("*") if p.is_file()}


def test_incremental_conflicts_exact_duplicates_and_third_month(archive_factory, trip, tmp_path, monkeypatch):
    april = ArchiveSpec.from_dict(archive_factory([("april.csv", [trip, dict(trip, ride_id="unchanged")])]))
    parent = tmp_path / "april"
    ingest([april], parent, Limits(batch_size=2))
    before = hashes(parent)
    may = ArchiveSpec.from_dict(archive_factory([("may.csv", [trip,
        dict(trip, ride_id="late-conflict"), dict(trip, ride_id="missing-end", end_station_id="")])],
        month="2026-05", filename="may.zip"))
    reader = __import__("src.v2.data.zipstream", fromlist=["stream_archive"]).stream_archive
    def no_old_zip(spec, *args):
        assert spec.source_month != "2026-04", "accepted April ZIP must never be reparsed"
        return reader(spec, *args)
    monkeypatch.setattr("src.v2.data.ingest.stream_archive", no_old_zip)
    work = tmp_path / "may"
    result = ingest([may], work, Limits(batch_size=2), parent=parent,
                    history={"reserved_rows": 8, "elapsed_seconds": 20, "row_ceiling": 100})
    assert result["parsed_rows"] == 5 and result["source_rows_parsed_this_operation"] == 3
    assert result["row_outcomes"] == {"CANONICAL": 4, "EXACT_DUPLICATE": 1}
    assert result["accounting"]["cumulative_reserved_rows"] == 12
    assert result["cache_reuse"]["source_rows_parsed_this_operation"] == 0
    from src.v2.data.source_verify import reconcile
    manifest=json.loads((work/"accepted/manifest.json").read_text())
    proof=tmp_path/"proof"
    proof.mkdir()
    checked=reconcile(may,work,proof,5,lambda:None,
        source_paths=[p["path"] for p in manifest["canonical_inputs"]],batch_size=1)
    assert checked["row_outcomes"] == {"CANONICAL":4,"EXACT_DUPLICATE":1}
    assert hashes(parent) == before
    may_before = hashes(work)
    june = ArchiveSpec.from_dict(archive_factory([("june.csv", [dict(trip, ended_at="2026-04-15 09:00:00"),
        dict(trip, ride_id="late-conflict", start_station_id=""), dict(trip, ride_id="")])],
        month="2026-06", filename="june.zip"))
    final = ingest([june], tmp_path / "june", Limits(batch_size=2), parent=work)
    assert final["parsed_rows"] == 8 and final["source_rows_parsed_this_operation"] == 3
    assert final["row_outcomes"] == {"CANONICAL": 2, "CONFLICTING_RIDE_ID": 5, "MISSING_RIDE_ID": 1}
    assert final["duplicate_intersections"]["conflicting_ride_ids"] == 2
    assert verify_ingest(tmp_path / "june", lambda: None)["quality_rows"] == 16
    assert hashes(parent) == before and hashes(work) == may_before


def test_parent_input_corruption_is_refused_before_next_source_parse(archive_factory, trip, tmp_path, monkeypatch):
    april = ArchiveSpec.from_dict(archive_factory([("a.csv", [trip])]))
    parent = tmp_path / "april"
    ingest([april], parent, Limits(batch_size=2))
    may = ArchiveSpec.from_dict(archive_factory([("m.csv", [dict(trip, ride_id="m")])], month="2026-05", filename="may.zip"))
    work = tmp_path / "may"
    ingest([may], work, Limits(batch_size=2), parent=parent)
    with (work / "staging/source-000.parquet").open("ab") as f:
        f.write(b"changed")
    def forbidden(*args):
        raise AssertionError("source parsed before parent authentication")
    monkeypatch.setattr("src.v2.data.ingest.stream_archive", forbidden)
    with pytest.raises(ValueError, match="input|hash"):
        ingest([may], tmp_path / "next", Limits(batch_size=2), parent=work)


def test_incremental_cache_failure_cannot_publish(archive_factory, trip, tmp_path, monkeypatch):
    from src.v2.data import recovery

    spec = ArchiveSpec.from_dict(archive_factory([("a.csv", [trip])]))
    parent = tmp_path / "parent"
    ingest([spec], parent, Limits(batch_size=2))
    monkeypatch.setattr(recovery, "verify_candidate_cache", lambda *args: (_ for _ in ()).throw(RuntimeError("injected cache failure")))
    work = tmp_path / "failed"
    with pytest.raises(RuntimeError, match="cache"):
        ingest([spec], work, Limits(batch_size=2), parent=parent)
    assert not (work / "accepted/manifest.json").exists()
    state = json.loads((work / "accounting.json").read_text())
    assert state["status"] == "FAILED_NO_RETRY" and state["reserved_rows"] == 2


def test_combined_disk_and_month_limits_are_independent():
    from src.v2.data.cached_batches import check_retained_budget

    check_retained_budget(total=80, baseline=30, max_total=100, max_new=60, margin=0)
    with pytest.raises(RuntimeError, match="combined"):
        check_retained_budget(total=95, baseline=30, max_total=100, max_new=60, margin=0)
    with pytest.raises(RuntimeError, match="retained"):
        check_retained_budget(total=101, baseline=50, max_total=100, max_new=60, margin=0)


def test_frequent_foreground_checks_keep_deadline_and_watchdog_sampling(tmp_path,monkeypatch):
    import threading
    import time
    from scripts.stage0_snapshot import ResourceGuard
    from src.v2.data.cached_batches import SampledResourceGuard

    guard=SampledResourceGuard(tmp_path,max_seconds=60)
    samples=[]
    monkeypatch.setattr(ResourceGuard,'check',lambda self:samples.append(True))
    for _ in range(100):
        guard.check()
    assert len(samples)==1
    worker=threading.Thread(target=guard.check)
    worker.start()
    worker.join()
    assert len(samples)==2
    guard.started=time.monotonic()-61
    with pytest.raises(RuntimeError,match='runtime'):
        guard.check()


def test_all_conflicts_leave_zero_canonical_rows_without_zero_outcome_categories(archive_factory, trip, tmp_path):
    a = ArchiveSpec.from_dict(archive_factory([("a.csv", [trip])]))
    parent = tmp_path/"parent"
    ingest([a], parent, Limits(batch_size=2))
    b = ArchiveSpec.from_dict(archive_factory([("b.csv", [dict(trip, ended_at="2026-04-15 09:00:00")])], month="2026-05", filename="b.zip"))
    result = ingest([b], tmp_path/"next", Limits(batch_size=2), parent=parent)
    assert result["canonical_rows"] == 0 and result["row_outcomes"] == {"CONFLICTING_RIDE_ID": 2}


@pytest.mark.parametrize("damage", [False, True])
def test_controller_runs_both_months_or_stops_before_june(archive_factory, trip, tmp_path, monkeypatch, damage):
    from src.v2.data import cached_batches

    monkeypatch.setattr(cached_batches, "ROOT", tmp_path)
    parent = tmp_path/"data/v2/stage1/april_fresh_verify_1"
    parent.parent.mkdir(parents=True)
    (tmp_path/"artifacts/v2/ingest").mkdir(parents=True)
    a = ArchiveSpec.from_dict(archive_factory([("a.csv", [trip])]))
    old = ingest([a], parent, Limits(batch_size=2))
    may = ArchiveSpec.from_dict(archive_factory([("m.csv", [dict(trip, ride_id="m")])], month="2026-05", filename="may.zip"))
    june = ArchiveSpec.from_dict(archive_factory([("j.csv", [dict(trip, ride_id="j")])], month="2026-06", filename="june.zip"))
    if damage:
        with may.path.open("ab") as f:
            f.write(b"damaged")
    record = "data/v2/stage1/april_fresh_verify_1/accounting.json"
    authority = {"prior_history": {"reserved_rows": old["reserved_rows"], "elapsed_seconds": old["accounting"]["elapsed_seconds"],
        "april_manifest_sha256": old["accounting"]["accepted_manifest_sha256"]},
        "preserved_receipts": {record: digest(tmp_path/record, lambda: None)},
        "proposed_combined_limits": {"max_new_runtime_seconds": 7200, "max_new_disk_bytes": 14*1024**3,
            "max_total_retained_stage1_disk_bytes": 18*1024**3, "max_aggregate_processing_rss_bytes": 2*1024**3,
            "min_free_disk_bytes": 10*1024**3, "min_available_ram_runtime_bytes": 512*1024**2,
            "cumulative_stage1_row_ceiling": old["reserved_rows"]+12000000},
        "proposed_month_limits": [dict(workspace=f"data/v2/stage1/{month}_initial", max_new_runtime_seconds=3600,
            max_new_row_reservations=5500000, max_new_disk_bytes=6*1024**3) for month in ("may", "june")]}
    if damage:
        with pytest.raises(ValueError, match="hash"):
            cached_batches.execute(authority, [may,june])
        assert not (parent.parent/"june_initial").exists()
        receipt = json.loads((parent.parent/"may_june_accounting.json").read_text())
        assert receipt["status"] == "FAILED_NO_RETRY" and receipt["new_reserved_rows"] == 0
    else:
        result = cached_batches.execute(authority, [may,june])
        assert result["status"] == "COMPLETE_MAY_JUNE_INITIAL_BATCHES_PASS"
        assert [m["new_source_rows"] for m in result["months"]] == [1,1]
        assert result["new_reserved_rows"] == 2000
        assert result["cumulative_reserved_rows"] == old["reserved_rows"]+2000
        assert verify_ingest(parent.parent/"june_initial", lambda: None)["parsed_rows"] == 3


def test_logical_hash_orders_bounded_ranges_under_small_spill_limit(tmp_path):
    import hashlib
    import duckdb
    from src.v2.data.reconcile import logical_digest

    db = duckdb.connect(config={"threads":1, "memory_limit":"256MB"})
    path = tmp_path/"occurrences.parquet"
    db.execute("CREATE TABLE items AS SELECT i+1 AS record_index,'source' AS source_manifest_id,'member' AS source_member,i+1 AS source_row_number,sha256(i::VARCHAR) AS content_sha256,'CANONICAL' AS row_outcome FROM range(40000) t(i) ORDER BY i DESC")
    db.execute("COPY items TO ? (FORMAT PARQUET)",[str(path)])
    db.close()
    db = duckdb.connect(config={"threads":1, "memory_limit":"16MB"})
    db.execute("SET max_temp_directory_size='1MB'")
    expected = hashlib.sha256()
    for i in range(40000):
        row = ["source","member",i+1,hashlib.sha256(str(i).encode()).hexdigest(),"CANONICAL"]
        expected.update((json.dumps(row,separators=(",",":"))+"\n").encode())
    assert logical_digest(db,path,40000,lambda:None,batch_size=1000) == expected.hexdigest()
    db.close()


@pytest.mark.parametrize("original_anchor",[True,False])
def test_retained_may_requires_original_anchor_and_preserves_failure(archive_factory,trip,tmp_path,monkeypatch,original_anchor):
    from src.v2.data import ingest as pipeline, reconcile as recon
    from src.v2.data.cached_batches import BatchGuard
    from src.v2.data.continue_cached import verify_retained_may

    a=ArchiveSpec.from_dict(archive_factory([("a.csv",[trip])]))
    parent=tmp_path/"april"
    ingest([a],parent,Limits(batch_size=2))
    b=ArchiveSpec.from_dict(archive_factory([("m.csv",[dict(trip,ride_id="may")])],month="2026-05",filename="may.zip"))
    work=tmp_path/"may"
    original=recon.finalize_ledger
    with monkeypatch.context() as patch:
        def fail(*args):
            original(*args)
            raise RuntimeError("injected post-output hash failure")
        patch.setattr(recon,"finalize_ledger",fail)
        with pytest.raises(RuntimeError,match="hash"):
            ingest([b],work,Limits(batch_size=2),parent=parent,
                   history={"reserved_rows":2,"elapsed_seconds":2,"row_ceiling":100})
    if not original_anchor:
        # Byte EOF and current cache hashes cannot replace missing original provenance.
        (work/"source_checkpoint.json").unlink()
    failed=(work/"accounting.json").read_bytes()
    backup=tmp_path/"executed_ingest.py"
    backup.write_bytes(Path(pipeline.__file__).read_bytes())
    code=pipeline.code_hashes()
    repo=Path(pipeline.__file__).resolve().parents[3]
    for name in ("scripts/stage0_followup.py","scripts/stage0_audit.py"):
        code[name]=digest(repo/name,lambda:None)
    authority={"execution_code_hashes":code}
    guard=BatchGuard(work,{"max_total_retained_stage1_disk_bytes":18*1024**3,"max_new_disk_bytes":14*1024**3},0,
        max_seconds=60,max_rss=2*1024**3,max_disk=6*1024**3,min_free=10*1024**3)
    def forbidden(*args,**kwargs):
        raise AssertionError("verification decoded source CSV")
    monkeypatch.setattr("src.v2.data.zipstream.csv.DictReader",forbidden)
    if not original_anchor:
        with pytest.raises(ValueError,match="provenance anchor missing"):
            verify_retained_may(b,parent,work,authority,
                {"executed_ingest_path":str(backup),"prior_may_charged_seconds":60},guard)
        assert (work/"accounting.json").read_bytes()==failed
        assert not (work/"accepted/manifest.json").exists()
        assert not (work/"acceptance_accounting.json").exists()
        return
    result=verify_retained_may(b,parent,work,authority,
        {"executed_ingest_path":str(backup),"prior_may_charged_seconds":60},guard)
    assert result["parsed_rows"]==2 and result["new_source_rows_original_attempt"]==1
    assert result["cache_reuse"]["source_rows_parsed_this_operation"]==0
    assert (work/"accounting.json").read_bytes()==failed
    assert verify_ingest(work,lambda:None)["quality_rows"]==4
    damaged=json.loads(failed)
    damaged["reserved_rows"]+=1
    (work/"accounting.json").write_text(json.dumps(damaged))
    with pytest.raises(ValueError,match="failed|addendum"):
        verify_ingest(work,lambda:None)
