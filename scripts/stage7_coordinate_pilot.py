"""Run one approved station-coordinate pilot on the September 2026 Parquet object."""
import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import shutil
import time

import psutil
import pyarrow.compute as pc
import pyarrow.parquet as pq

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from scripts.stage2_native_benchmark import COLUMNS
from src.v2.data.cached_batches import SampledResourceGuard
from src.v2.data.collections import _authenticate
from src.v2.data.ingest import connection
from src.v2.data.station_geometry import MAX_RADIUS_METRES, MIN_DATES, MIN_OCCURRENCES, coordinate_endpoints, month_locations
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase

GIB = 1024**3
SCOPE = "STAGE7_COORDINATES_SEPTEMBER_2026_V1"
ROWS = 4_982_855
SHARDS = 16
LIMITS = dict(seconds=2700, source_rows=ROWS, endpoint_projections=2*ROWS,
              authentication_bytes=GIB, rss_bytes=2*GIB, disk_bytes=3*GIB, free_disk_bytes=10*GIB)
POLICY = dict(min_occurrences=MIN_OCCURRENCES, min_utc_dates=MIN_DATES, max_radius_metres=MAX_RADIUS_METRES)
PROJECTED = COLUMNS + ["start_lat","start_lng","end_lat","end_lng"]


def extract(db, source, work, check):
    """Keep exact paired observations in bounded, reusable per-station shards."""
    dispositions = Counter()
    observed_without_pair = set()
    written = 0
    directory = work/"points"
    directory.mkdir(exist_ok=False)
    with pq.ParquetFile(source) as parquet, ExitStack() as files:
        writers = {}
        seen = 0
        for batch in parquet.iter_batches(batch_size=32768, columns=PROJECTED):
            check()
            seen += batch.num_rows
            db.register("raw",batch)
            db.execute("CREATE TEMP TABLE classified AS "+coordinate_endpoints())
            groups = db.execute("SELECT direction,geometry_status,count(*) FROM classified GROUP BY ALL").fetchall()
            if sum(n for _,_,n in groups)!=2*batch.num_rows:
                raise ValueError("endpoint population differs")
            for direction,status,n in groups:
                dispositions[direction,status]+=n
            observed_without_pair.update(db.execute("""SELECT DISTINCT station,strftime(instant,'%Y-%m')
                FROM classified WHERE geometry_status IN ('MISSING_COORDINATE_PAIR','INVALID_COORDINATE_PAIR')""").fetchall())
            points = db.execute(f"""SELECT (hash(station)%{SHARDS})::INTEGER AS shard,
                station,instant,record_index,direction,latitude,longitude,geometry_status
                FROM classified WHERE geometry_status='QUALIFYING'""").to_arrow_table()
            if points.num_rows:
                for shard in pc.unique(points["shard"]).to_pylist():
                    subset = points.filter(pc.equal(points["shard"],shard)).drop(["shard"])
                    if shard not in writers:
                        writers[shard]=files.enter_context(pq.ParquetWriter(
                            directory/f"{shard:02d}.parquet",subset.schema,compression="zstd"))
                    writers[shard].write_table(subset)
                    written+=subset.num_rows
            db.execute("DROP TABLE classified")
            db.unregister("raw")
        if seen!=parquet.metadata.num_rows:
            raise ValueError("source footer population differs")
    if written!=sum(n for (_,status),n in dispositions.items() if status=="QUALIFYING"):
        raise ValueError("coordinate output population differs")
    return seen, dispositions, observed_without_pair


def summarize_shards(db, work, unavailable, check):
    locations=[]
    for path in sorted((work/"points").glob("*.parquet")):
        check()
        db.read_parquet(str(path)).create_view("coordinate_observations")
        result=db.execute(month_locations()).to_arrow_table().to_pylist()
        db.execute("DROP VIEW coordinate_observations")
        for item in result:
            unavailable.discard((item["station"],item["event_month"].strftime("%Y-%m")))
        locations.extend(result)
    return sorted(locations,key=lambda r:(r["station"],r["event_month"]))


def run(root, work, auth_path):
    payload=auth_path.read_bytes()
    auth=json.loads(payload)
    if (auth.get("scope"),auth.get("status"),auth.get("limits"),auth.get("policy")) != (
            SCOPE,"OWNER_APPROVED",LIMITS,POLICY):
        raise ValueError("exact owner-approved coordinate pilot grant required")
    if shutil.disk_usage(work.parent).free < 13*GIB or psutil.virtual_memory().available < GIB:
        raise ValueError("insufficient launch reserves")
    work.mkdir(exist_ok=False)
    (work/"authorization.json").write_bytes(payload)
    budget=dict(status="RUNNING",authorization_sha256=hashlib.sha256(payload).hexdigest(),
                source_rows=0,endpoint_projections=0,authentication_bytes=0,phases={},
                runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    def persist():
        save_json(work/"budget.json",budget)
    persist()
    guard=SampledResourceGuard(work,max_seconds=LIMITS["seconds"],max_rss=LIMITS["rss_bytes"],
        max_disk=LIMITS["disk_bytes"],min_free=LIMITS["free_disk_bytes"],min_available_ram=GIB//2)

    def reserve(key,n):
        guard.check()
        if budget[key]+n>LIMITS[key]:
            raise ValueError(key+" ceiling")
        budget[key]+=n
        persist()

    def verify(pin,boundary):
        reserve("authentication_bytes",pin["bytes"])
        return _authenticate(pin,boundary,guard.check)

    def phase(name,fn):
        start=time.monotonic()
        try:
            return fn()
        finally:
            budget["phases"][name]=time.monotonic()-start
            persist()

    def load_inputs():
        pins=auth["inputs"]
        stage1=json.loads(verify(pins["stage1_manifest"],root/"data/v2/stage1").read_text())
        s2root=root/"data/v2/stage2/full_stage_20261101_v3"
        verify(pins["stage2_manifest"],s2root)
        s2budget=json.loads(verify(pins["stage2_budget"],s2root).read_text())
        proof=json.loads(verify(pins["identity_checkpoint"],s2root).read_text())
        identity=proof["proof"]
        decisions=proof["decisions"]
        if (s2budget["accepted_manifest_sha256"]!=pins["stage2_manifest"]["sha256"]
                or s2budget["identity_checkpoint"]!=pins["identity_checkpoint"]
                or identity["root"]!=pins["stage1_manifest"]["sha256"] or not identity["complete"]
                or len(identity["exhaustive_predicates"])!=24
                or not all(x["eof"] for x in identity["exhaustive_predicates"])
                or identity["keys"]!=len(decisions) or identity["decisions_hash"]!=contract_hash(decisions)):
            raise ValueError("accepted identity proof differs")
        if stage1["source_month"]!="2026-09" or stage1["objects"]!=[pins["source"]]:
            raise ValueError("accepted source pin differs")
        return verify(pins["source"],root/"data/v2/stage1"), decisions

    try:
        guard.start()
        source,decisions=phase("authenticate_inputs",load_inputs)
        with pq.ParquetFile(source) as parquet:
            footer=parquet.metadata
            if footer.num_rows!=ROWS:
                raise ValueError("approved September population differs")
            budget["projected_compressed_bytes"]=sum(
                chunk.total_compressed_size for g in range(footer.num_row_groups)
                for i in range(footer.num_columns)
                if (chunk:=footer.row_group(g).column(i)).path_in_schema.split(".",1)[0] in PROJECTED
            )
        reserve_phase(guard,spill_bytes=GIB,output_bytes=512*1024**2)
        reserve("source_rows",ROWS)
        reserve("endpoint_projections",2*ROWS)
        outputs={}

        def pin_outputs(paths):
            reserve("authentication_bytes",sum(path.stat().st_size for path in paths))
            for path in paths:
                outputs[path.relative_to(work).as_posix()]=dict(bytes=path.stat().st_size,sha256=digest(path,guard.check))

        with connection(work) as db:
            db.execute("CREATE TEMP TABLE exceptional_identity(ride VARCHAR,first_row BIGINT,conflict BOOLEAN)")
            if decisions:
                db.executemany("INSERT INTO exceptional_identity VALUES (?,?,?)",
                    [(ride,*record) for ride,record in decisions.items()])
            seen,dispositions,unavailable=phase("project_source_once",lambda:extract(db,source,work,guard.check))
            if seen!=ROWS:
                raise ValueError("pilot population does not reconcile")

            def checkpoint():
                missing=work/"observations_without_pair.json"
                save_json(missing,sorted(unavailable))
                pin_outputs([missing,*sorted((work/"points").glob("*.parquet"))])
                descriptor=work/"extraction_checkpoint.json"
                save_json(descriptor,dict(status="PASS_EXTRACTED_POINTS_ONLY",
                    source=auth["inputs"]["source"],identity_checkpoint=auth["inputs"]["identity_checkpoint"],
                    authorization_sha256=budget["authorization_sha256"],runner_sha256=budget["runner_sha256"],
                    source_rows=seen,endpoint_dispositions=[[d,s,n] for (d,s),n in sorted(dispositions.items())],
                    outputs=outputs))
                pin_outputs([descriptor])
                budget["extraction_checkpoint"]=outputs[descriptor.name]

            phase("authenticate_extraction_checkpoint",checkpoint)
            locations=phase("summarize_months",lambda:summarize_shards(db,work,unavailable,guard.check))
        output=work/"locations.json"
        output.write_text(json.dumps(locations,default=lambda value:value.isoformat(),separators=(",",":")),
                          encoding="utf-8")
        save_json(work/"unavailable.json",sorted(unavailable))
        phase("authenticate_summary_outputs",lambda:pin_outputs([output,work/"unavailable.json"]))
        status=Counter((loc["event_month"].strftime("%Y-%m"),loc["status"]) for loc in locations)
        status.update((month,"NO_USABLE_PAIR") for _,month in unavailable)
        sample=[{**loc,"event_month":loc["event_month"].isoformat(),
                 "point":dict(loc["point"],instant=loc["point"]["instant"].isoformat()) if loc["point"] else None}
                for loc in locations if loc["station"] in {"6140.05","6233.04"}]
        receipt=dict(status="PASS_COORDINATE_PILOT_ONLY",policy=POLICY,inputs=auth["inputs"],outputs=outputs,
            sources={"2026-09":seen},endpoint_dispositions=[[d,s,n] for (d,s),n in sorted(dispositions.items())],
            coverage=[[m,s,n] for (m,s),n in sorted(status.items())],samples=sample,
            rights="NOT_VERIFIED",phases=budget["phases"],resources=guard.measurements(),
            projected_compressed_bytes=budget["projected_compressed_bytes"])
        save_json(work/"pilot_receipt.json",receipt)
        budget["status"]=receipt["status"]
    except BaseException as exc:
        budget.update(status="STOPPED",reason=str(exc))
        raise
    finally:
        guard.stop()
        budget["resources"]=guard.measurements()
        persist()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization",type=Path,required=True)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    run(root,root/"data/v2/stage7/coordinate_pilot_202609_v1",args.authorization)


if __name__=="__main__":
    main()
