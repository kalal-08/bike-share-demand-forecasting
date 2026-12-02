import hashlib
import json

import pytest

from scripts import stage7_history_pilot as pilot
from scripts.stage7_history_pilot import run, summarize, verify_parity
from src.v2.data.ingest import connection, write_query


def test_ledger_reuse_exact_counts_and_masks(tmp_path):
    with connection(tmp_path) as db:
        db.execute("""CREATE TABLE ledger(station VARCHAR,direction VARCHAR,
            instant TIMESTAMPTZ,candidates TIMESTAMPTZ[],outcome VARCHAR);
            CREATE TABLE catalog(station VARCHAR);
            INSERT INTO catalog VALUES ('001'),('002');
            CREATE TABLE cohort AS SELECT station FROM catalog WHERE station='001';
            INSERT INTO ledger VALUES
            ('001','departures','2025-11-02 05:15:00Z',[],'COUNTED'),
            ('001','departures','2025-11-02 05:40:00Z',[],'COUNTED'),
            ('002','arrivals','2025-10-31 23:01:00Z',[],'OUT_OF_COHORT'),
            ('002','arrivals','2025-10-31 23:01:00Z',[],'EXACT_DUPLICATE'),
            (NULL,'arrivals','2025-11-02 05:30:00Z',[],'MISSING_STATION_ID'),
            ('001','arrivals',NULL,['2025-11-02 05:30:00Z','2025-11-02 06:30:00Z'],'TEMPORAL_UNCERTAINTY'),
            ('001','departures',NULL,[],'UNRESOLVED_RIDE_ID'),
            ('002','arrivals','2025-11-02 07:00:00Z',[],'CONFLICTING_RIDE_ID'),
            ('invalid','departures','2025-11-02 05:30:00Z',[],'CONFLICTING_RIDE_ID'),
            ('002','arrivals','2025-11-02 05:30:00Z',[],'INVALID_DURATION');
            CREATE TABLE reference_counts(station VARCHAR,direction VARCHAR,bucket TIMESTAMPTZ,n BIGINT);
            INSERT INTO reference_counts VALUES
            ('001','departures','2025-11-02 05:00:00Z',1),('001','departures','2025-11-02 05:00:00Z',1);
            CREATE TABLE reference_masks(station VARCHAR,direction VARCHAR,bucket TIMESTAMPTZ,outcome VARCHAR);
            INSERT INTO reference_masks VALUES
            ('001','arrivals','2025-11-02 05:00:00Z','TEMPORAL_UNCERTAINTY'),
            ('001','arrivals','2025-11-02 06:00:00Z','TEMPORAL_UNCERTAINTY'),
            ('001','departures',NULL,'UNRESOLVED_RIDE_ID')""")
        assert sum(n for _, _, n in summarize(db)) == 10
        assert verify_parity(db) == ("002", 1)
        assert db.execute("SELECT station,CAST(bucket AS VARCHAR),n FROM pilot_counts WHERE station='002'").fetchone() == (
            "002", "2025-10-31 23:00:00+00", 1)
        assert db.execute("SELECT count(*) FROM pilot_masks").fetchone() == (4,)
        db.execute("DELETE FROM reference_masks WHERE bucket IS NULL")
        with pytest.raises(ValueError, match="masks parity failed"):
            verify_parity(db)


def test_unapproved_pilot_refuses_before_creating_work(tmp_path):
    auth = tmp_path / "proposal.json"
    auth.write_text(json.dumps({"status": "PROPOSED"}))
    work = tmp_path / "pilot"
    with pytest.raises(ValueError, match="exact owner-approved pilot grant required"):
        run(tmp_path, work, auth)
    assert not work.exists()


def test_unknown_disposition_fails_closed(tmp_path):
    with connection(tmp_path) as db:
        db.execute("""CREATE TABLE catalog AS SELECT '001' station;
            CREATE TABLE ledger AS SELECT '001' station,'departures' direction,
            '2025-11-02 05:00:00Z'::TIMESTAMPTZ instant,[]::TIMESTAMPTZ[] candidates,
            'UNKNOWN_RULE' outcome""")
        with pytest.raises(ValueError, match="unsupported ledger rows: 1"):
            summarize(db)



def test_pilot_runner_authenticates_reserves_and_writes_receipt(tmp_path, monkeypatch):
    stage2 = tmp_path / "data/v2/stage2/full_stage_20261101_v3"
    stage2.mkdir(parents=True)
    with connection(stage2) as db:
        db.execute("""CREATE TABLE endpoints(station VARCHAR,direction VARCHAR,instant TIMESTAMPTZ,
              candidates TIMESTAMPTZ[],outcome VARCHAR);
            INSERT INTO endpoints VALUES
            ('s0000','departures','2025-11-02 05:15:00Z',[],'COUNTED'),
            ('s0100','arrivals','2025-11-02 05:40:00Z',[],'OUT_OF_COHORT'),
            ('s0000','arrivals',NULL,['2025-11-02 05:30:00Z','2025-11-02 06:30:00Z'],'TEMPORAL_UNCERTAINTY')""")
        objects = {
            "labels/2025-11/ledger.parquet": "SELECT * FROM endpoints",
            "labels/2025-11/counts.parquet": """SELECT station,direction,
                date_trunc('hour',instant) bucket,1::BIGINT n FROM endpoints WHERE outcome='COUNTED'""",
            "labels/2025-11/masks.parquet": """SELECT station,direction,date_trunc('hour',t) bucket,outcome
                FROM endpoints CROSS JOIN UNNEST(candidates) x(t) WHERE outcome='TEMPORAL_UNCERTAINTY'""",
            "source_id_observations.parquet": "SELECT printf('s%04d',i) AS source_station_id FROM range(2674) r(i)",
        }
        for name, query in objects.items():
            write_query(db, query, stage2 / name, lambda: None)
    cohort = stage2 / "training_cohort.json"
    cohort.write_text(json.dumps({"source_station_ids": [f"s{i:04d}" for i in range(100)]}))

    def pin(path):
        payload = path.read_bytes()
        return dict(path=str(path), bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())

    manifest = stage2 / "manifest.json"
    manifest.write_text(json.dumps({"outputs": {
        name: pin(stage2 / name) for name in (*objects, cohort.name)
    }}))
    ref = pin(manifest)
    closure = tmp_path / "artifacts/v2/stage2/stage2_v3_closure.json"
    closure.parent.mkdir(parents=True)
    closure.write_text(json.dumps({"status": "PASS_RESEARCH_SCOPE", "accepted_manifest": ref}))
    auth = tmp_path / "synthetic-authorization.json"
    auth.write_text(json.dumps(dict(scope=pilot.SCOPE, status="OWNER_APPROVED", limits=pilot.LIMITS,
                                    source_manifest_sha256=ref["sha256"])))
    monkeypatch.setattr(pilot, "NOVEMBER_LEDGER_ROWS", 3)

    work = tmp_path / "pilot"
    run(tmp_path, work, auth)
    receipt = json.loads((work / "pilot_receipt.json").read_text())
    budget = json.loads((work / "budget.json").read_text())
    assert receipt["status"] == budget["status"] == "PASS_LEDGER_PILOT_ONLY"
    assert receipt["counts_and_masks_match"] and receipt["non_cohort_station"] == ["s0100", 1]
    assert budget["ledger_rows"] == 3 and budget["reference_rows"] == 2677
    assert budget["authentication_bytes"] == ref["bytes"] + sum(
        pin(stage2 / name)["bytes"] for name in (*objects, cohort.name)
    ) + sum(output["bytes"] for output in receipt["outputs"].values())
    for output in receipt["outputs"].values():
        assert pin(work / output["path"])["sha256"] == output["sha256"]
    with pytest.raises(FileExistsError):
        run(tmp_path, work, auth)
