"""Measure and verify a single accepted Stage 2 ledger reuse pilot."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import time

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.data.collections import _authenticate
from src.v2.data.ingest import connection, write_query

MIB = 1024**2
GIB = 1024**3
SCOPE = "STAGE7_HISTORY_NOVEMBER_2025_LEDGER_PILOT"
LIMITS = dict(seconds=2700, ledger_rows=13668208, reference_rows=859191,
              authentication_bytes=512*MIB, rss_bytes=2*GIB, disk_bytes=3*GIB,
              free_disk_bytes=10*GIB, launch_ram_bytes=GIB, running_ram_bytes=512*MIB)
NOVEMBER_LEDGER_ROWS = 6_834_104
LEDGER_COLUMNS = "station,direction,instant,candidates,outcome"
COUNTABLE = "('COUNTED','OUT_OF_COHORT')"
MASKED = "('CONFLICTING_RIDE_ID','UNRESOLVED_RIDE_ID','UNSUPPORTED_QUALITY','TEMPORAL_UNCERTAINTY')"


def summarize(db):
    # The accepted catalog recovers the syntactic station-ID gate omitted by the ledger.
    bad = db.execute(f"""SELECT count(*) FROM ledger l
        WHERE direction IS NULL OR direction NOT IN ('arrivals','departures')
        OR outcome IS NULL OR outcome NOT IN ('COUNTED','OUT_OF_COHORT',
            'OUTSIDE_WINDOW','EXACT_DUPLICATE','CONFLICTING_RIDE_ID',
            'INVALID_DURATION','MISSING_STATION_ID','INVALID_STATION_ID',
            'UNRESOLVED_RIDE_ID','UNSUPPORTED_QUALITY','TEMPORAL_UNCERTAINTY')
        OR (outcome IN {COUNTABLE} AND (instant IS NULL OR NOT EXISTS
            (SELECT 1 FROM catalog c WHERE c.station=l.station)))""").fetchone()[0]
    if bad:
        raise ValueError("unsupported ledger rows: "+str(bad))
    db.execute(f"""CREATE TEMP TABLE pilot_counts AS
        SELECT station,direction,date_trunc('hour',instant) bucket,count(*)::BIGINT n
        FROM ledger WHERE outcome IN {COUNTABLE} GROUP BY ALL""")
    db.execute(f"""CREATE TEMP TABLE pilot_masks AS
        SELECT DISTINCT station,direction,date_trunc('hour',t) bucket,outcome
        FROM ledger JOIN catalog USING(station)
        CROSS JOIN UNNEST(CASE WHEN instant IS NOT NULL THEN [instant]
          WHEN len(candidates)>0 THEN candidates ELSE [NULL::TIMESTAMPTZ] END) x(t)
        WHERE outcome IN {MASKED}""")
    return db.execute("""SELECT direction,outcome,count(*) FROM ledger
        GROUP BY ALL ORDER BY direction,outcome""").fetchall()


def verify_parity(db):
    for name in ("counts", "masks"):
        actual = f"SELECT p.* FROM pilot_{name} p JOIN cohort USING(station)"
        expected = ("SELECT station,direction,bucket,sum(n)::BIGINT n FROM reference_counts GROUP BY ALL"
                    if name == "counts" else "SELECT DISTINCT station,direction,bucket,outcome FROM reference_masks")
        differences = db.execute(f"""WITH expected AS ({expected}), actual AS ({actual})
            SELECT (SELECT count(*) FROM (SELECT * FROM expected EXCEPT SELECT * FROM actual)),
                   (SELECT count(*) FROM (SELECT * FROM actual EXCEPT SELECT * FROM expected))""").fetchone()
        if differences != (0, 0):
            raise ValueError(f"{name} parity failed (missing, unexpected): {differences}")
    non_cohort = db.execute("""SELECT station,sum(n)::BIGINT FROM pilot_counts
        WHERE station NOT IN (SELECT station FROM cohort) GROUP BY station ORDER BY station LIMIT 1""").fetchone()
    if not non_cohort or non_cohort[1] <= 0:
        raise ValueError("no observed non-cohort station verified")
    return non_cohort


def run(root, work, authorization):
    auth_bytes = authorization.read_bytes()
    auth = json.loads(auth_bytes)
    if auth.get("scope") != SCOPE or auth.get("limits") != LIMITS or auth.get("status") != "OWNER_APPROVED":
        raise ValueError("exact owner-approved pilot grant required")
    if (shutil.disk_usage(work.parent).free < LIMITS["free_disk_bytes"]+LIMITS["disk_bytes"]
            or psutil.virtual_memory().available < LIMITS["launch_ram_bytes"]):
        raise ValueError("launch resource reserve is insufficient")
    work.mkdir(exist_ok=False)
    (work/"authorization.json").write_bytes(auth_bytes)
    budget_path = work/"budget.json"
    budget = dict(status="RUNNING", grant_sha256=hashlib.sha256(auth_bytes).hexdigest(),
                  ledger_rows=0, reference_rows=0, authentication_bytes=0, phase_seconds={},
                  projected_input_compressed_bytes={},
                  runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    save_json(budget_path, budget)
    guard = ResourceGuard(work, max_seconds=LIMITS["seconds"], max_rss=LIMITS["rss_bytes"],
                          max_disk=LIMITS["disk_bytes"], min_free=LIMITS["free_disk_bytes"],
                          min_available_ram=LIMITS["running_ram_bytes"])
    def reserve(key, amount):
        guard.check()
        if amount < 0 or budget[key]+amount > LIMITS[key]:
            raise ValueError(key+" ceiling")
        budget[key] += amount
        save_json(budget_path, budget)

    def authenticate(pin, boundary):
        reserve("authentication_bytes", pin["bytes"])
        return _authenticate(pin, boundary, guard.check)

    def phase(name, action):
        start = time.monotonic()
        try:
            return action()
        finally:
            budget["phase_seconds"][name] = time.monotonic()-start
            save_json(budget_path, budget)

    try:
        guard.start()
        receipt = json.loads((root/"artifacts/v2/stage2/stage2_v3_closure.json").read_text())
        stage2 = root/"data/v2/stage2/full_stage_20261101_v3"
        ref = receipt["accepted_manifest"]
        if auth.get("source_manifest_sha256") != ref["sha256"] or receipt["status"] != "PASS_RESEARCH_SCOPE":
            raise ValueError("accepted input pin differs from the pilot grant")

        def inputs():
            manifest = json.loads(authenticate(ref, stage2).read_text())
            pins = {name.replace(chr(92),"/"): pin for name,pin in manifest["outputs"].items()}
            return {key: authenticate(pins[name],stage2) for key,name in {
                "ledger":"labels/2025-11/ledger.parquet",
                "reference_counts":"labels/2025-11/counts.parquet",
                "reference_masks":"labels/2025-11/masks.parquet",
                "metadata":"source_id_observations.parquet",
                "cohort":"training_cohort.json"}.items()}

        paths = phase("authenticate_inputs", inputs)
        with connection(work) as db:
            cohort = json.loads(paths["cohort"].read_text())["source_station_ids"]
            if len(cohort) != 100 or len(set(cohort)) != 100:
                raise ValueError("unexpected frozen cohort")
            db.execute("CREATE TEMP TABLE cohort AS SELECT unnest(?::VARCHAR[]) station", [cohort])
            def load():
                for name,columns in {
                    "ledger":LEDGER_COLUMNS, "reference_counts":"station,direction,bucket,n",
                    "reference_masks":"station,direction,bucket,outcome", "metadata":"source_station_id"
                }.items():
                    with pq.ParquetFile(paths[name]) as file:
                        rows = file.metadata.num_rows
                        projected = set(columns.split(","))
                        budget["projected_input_compressed_bytes"][name] = sum(
                            chunk.total_compressed_size
                            for group in range(file.metadata.num_row_groups)
                            for idx in range(file.metadata.num_columns)
                            if (chunk := file.metadata.row_group(group).column(idx))
                            .path_in_schema.split(".", 1)[0] in projected
                        )
                    if name == "ledger" and rows != NOVEMBER_LEDGER_ROWS:
                        raise ValueError("November ledger population differs")
                    reserve("ledger_rows" if name == "ledger" else "reference_rows", rows)
                    db.execute(f"CREATE TEMP TABLE {name} AS SELECT {columns} FROM read_parquet(?)", [str(paths[name])])
                    guard.check()
                db.execute("CREATE TEMP TABLE catalog AS SELECT DISTINCT source_station_id AS station FROM metadata")
                if db.execute("SELECT count(*) FROM catalog").fetchone()[0] != 2674:
                    raise ValueError("unexpected catalog size")
            phase("read_projected_columns", load)
            dispositions = phase("aggregate", lambda: summarize(db))
            if sum(n for _,_,n in dispositions) != NOVEMBER_LEDGER_ROWS:
                raise ValueError("directional dispositions do not reconcile")
            if db.execute("SELECT coalesce(sum(n),0) FROM pilot_counts").fetchone()[0] != sum(
                    n for _,outcome,n in dispositions if outcome in {"COUNTED","OUT_OF_COHORT"}):
                raise ValueError("countable endpoints do not reconcile")
            station = phase("verify_exact_parity", lambda: verify_parity(db))
            outputs = {}
            def publish():
                from scripts.stage0_audit import digest
                for name in ("counts","masks"):
                    path = work/(name+".parquet")
                    write_query(db, "SELECT * FROM pilot_"+name, path, guard.check)
                    size = path.stat().st_size
                    reserve("authentication_bytes", size)
                    outputs[name] = dict(path=path.name, bytes=size, sha256=digest(path,guard.check))
            phase("write_and_authenticate_outputs", publish)
        guard.check()
        proof = dict(status="PASS_LEDGER_PILOT_ONLY", scope=SCOPE, source_manifest_sha256=ref["sha256"],
                     counts_and_masks_match=True, non_cohort_station=station, dispositions=dispositions,
                     outputs=outputs, resources=guard.measurements(), phase_seconds=budget["phase_seconds"],
                     projected_input_compressed_bytes=budget["projected_input_compressed_bytes"],
                     runner_sha256=budget["runner_sha256"])
        save_json(work/"pilot_receipt.json",proof)
        budget["status"] = proof["status"]
    except BaseException as exc:
        budget.update(status="STOPPED", reason=str(exc))
        raise
    finally:
        guard.stop()
        budget["resources"] = guard.measurements()
        save_json(budget_path,budget)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization",type=Path,required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    run(root,root/"data/v2/stage7/history_pilot_202511_v1",args.authorization)


if __name__ == "__main__":
    main()
