"""Build local all-ID history and forecast packs from accepted research artifacts."""
import argparse
from collections import defaultdict
from datetime import date, timedelta
import hashlib
import json
import os
from pathlib import Path
import shutil
import time

import psutil
import pyarrow.parquet as pq

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from scripts.stage7_history_pilot import LEDGER_COLUMNS, summarize, verify_parity
from src.v2.data.cached_batches import SampledResourceGuard
from src.v2.data.collections import _authenticate
from src.v2.data.ingest import connection, write_query
from src.v2.data.verification import reserve_phase

GIB = 1024**3
SCOPE = "STAGE7_ALL_STATION_HISTORY_EXPLORE_V1"
LIMITS = dict(seconds=5400, ledger_rows=188106820, reference_rows=22186600,
              forecast_rows=10713600, authentication_bytes=8*GIB, rss_bytes=2*GIB,
              disk_bytes=8*GIB, free_disk_bytes=10*GIB)
START = "2024-10-01T04:00:00Z"
END = "2026-10-01T04:00:00Z"
DIRECTIONS = ("departures", "arrivals")
FORECAST_COLUMNS = ("source_station_id", "direction", "origin_utc", "lead", "target_start",
                    "point", "lower", "upper", "label", "prediction_status", "label_status")


def compact(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


class Run:
    def __init__(self, root, work, grant, *, resume=False):
        self.root, self.work = root, work
        self.auth = json.loads(grant.read_text())
        if (self.auth.get("status"), self.auth.get("scope"), self.auth.get("limits")) != ("OWNER_APPROVED", SCOPE, LIMITS):
            raise ValueError("exact full-run grant required")
        if shutil.disk_usage(work.parent).free < 18*GIB or psutil.virtual_memory().available < GIB:
            raise ValueError("insufficient launch reserves")
        identity=hashlib.sha256(grant.read_bytes()).hexdigest()
        code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        self.packs = {}
        self.pack_bytes = 0
        self.verified = set()
        self.adopt_history = False
        if resume:
            self.budget=json.loads((work/"budget.json").read_text())
            if self.budget["grant_sha256"]!=identity or self.budget["status"]=="PASS_LOCAL_DATA_EXPORT":
                raise ValueError("resume requires matching authority and an incomplete run")
            if self.budget["runner_sha256"]!=code:
                before=(work/"forecast_failed_budget.json").read_bytes()
                old=(work/"windowed_runner.py").read_bytes()
                if (self.budget != json.loads(before) or self.budget["status"]!="STOPPED"
                        or len(self.budget["months"])!=23 or self.budget["forecast_rows"]!=115200
                        or "export_history_bounded" not in self.budget["phases"]
                        or "Out of Memory" not in self.budget.get("reason","")
                        or hashlib.sha256(old).hexdigest()!=self.budget["runner_sha256"]
                        or (work/"web/forecast").exists() or (work/"web/manifest.json").exists()):
                    raise ValueError("unexpected recovery lineage")
                self.adopt_history = True
                self.budget["forecast_recovery"]={"failed_budget_sha256":hashlib.sha256(before).hexdigest(),
                    "previous_runner_sha256":self.budget["runner_sha256"]}
                self.budget["runner_sha256"]=code
            elif (work/"web").exists():
                raise ValueError("unverified pack files require a scoped recovery")
        else:
            work.mkdir(exist_ok=False)
            shutil.copyfile(grant, work/"authorization.json")
            self.budget=dict(status="RUNNING", ledger_rows=0, reference_rows=0, forecast_rows=0,
                             authentication_bytes=0, phases={}, months={}, created_epoch=time.time(),
                             grant_sha256=identity,runner_sha256=code)
        remaining=LIMITS["seconds"]-(time.time()-self.budget["created_epoch"])
        if remaining<=0: raise ValueError("original full-run clock exhausted")
        self.guard=SampledResourceGuard(work,max_seconds=remaining,max_rss=LIMITS["rss_bytes"],
            max_disk=LIMITS["disk_bytes"],min_free=LIMITS["free_disk_bytes"],min_available_ram=GIB//2)
        self.budget["status"]="RUNNING"
        self.persist()

    def persist(self):
        save_json(self.work/"budget.json", self.budget)

    def reserve(self, key, n):
        self.guard.check()
        if self.budget[key]+n > LIMITS[key]:
            raise ValueError(key+" ceiling")
        self.budget[key] += n
        self.persist()

    def verify(self, pin, boundary):
        self.reserve("authentication_bytes", pin["bytes"])
        return _authenticate(pin, boundary, self.guard.check)

    def pin(self, path):
        size = path.stat().st_size
        self.reserve("authentication_bytes", size)
        return dict(path=str(path), bytes=size, sha256=digest(path,self.guard.check))

    def phase(self, name, action):
        started = time.monotonic()
        try:
            return action()
        finally:
            self.budget["phases"][name] = time.monotonic()-started
            self.persist()

    def load(self, db, name, path, columns, counter):
        with pq.ParquetFile(path) as f:
            n = f.metadata.num_rows
        self.reserve(counter,n)
        db.execute(f"CREATE TEMP TABLE {name} AS SELECT {columns} FROM read_parquet(?)", [str(path)])
        if db.execute(f"SELECT count(*) FROM {name}").fetchone()[0] != n:
            raise ValueError("projected source population differs")
        return n

    def pack(self, name, value):
        payload = compact(value)
        if len(payload)>8*1024**2 or self.pack_bytes + len(payload) > 3*GIB:
            raise ValueError("pack allocation ceiling")
        path = self.work/"web"/name
        if self.adopt_history and name.startswith("history/"):
            if path.stat().st_size!=len(payload) or path.read_bytes()!=payload:
                raise ValueError("retained history pack differs: "+name)
            self.verified.add(name)
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as f:
                f.write(payload)
        self.pack_bytes += len(payload)
        self.packs[name] = dict(bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest())

    def verify_packs(self):
        pending={k:v for k,v in self.packs.items() if k not in self.verified}
        self.reserve("authentication_bytes",sum(pin["bytes"] for pin in pending.values()))
        for i,(name,pin) in enumerate(pending.items()):
            if i%64==0: self.guard.check()
            path=self.work/"web"/name
            if path.stat().st_size!=pin["bytes"] or hashlib.sha256(path.read_bytes()).hexdigest()!=pin["sha256"]:
                raise ValueError("pack readback differs: "+name)


def read_pin(root, name, key):
    return json.loads((root/"artifacts/v2"/name).read_text())[key]


def reduce_batches(db, batches, check):
    db.execute("""CREATE TEMP TABLE counts_partial(station VARCHAR,direction VARCHAR,bucket TIMESTAMPTZ,n BIGINT);
        CREATE TEMP TABLE masks_partial(station VARCHAR,direction VARCHAR,bucket TIMESTAMPTZ,outcome VARCHAR)""")
    disposition=defaultdict(int)
    for batch in batches:
        check()
        db.register("ledger",batch)
        for direction,outcome,n in summarize(db):
            disposition[direction,outcome]+=n
        for name in ("counts","masks"):
            db.execute(f"INSERT INTO {name}_partial SELECT * FROM pilot_{name}; DROP TABLE pilot_{name}")
        db.unregister("ledger")
    db.execute("""CREATE TEMP TABLE pilot_counts AS
        SELECT station,direction,bucket,sum(n)::BIGINT n FROM counts_partial GROUP BY ALL;
        DROP TABLE counts_partial;
        CREATE TEMP TABLE pilot_masks AS SELECT DISTINCT * FROM masks_partial;
        DROP TABLE masks_partial""")
    return [(d,o,n) for (d,o),n in sorted(disposition.items())]


def relations(db, run, pins, month, directory):
    for table,suffix,columns in (
        ("reference_counts","counts","station,direction,bucket,n"),
        ("reference_masks","masks","station,direction,bucket,outcome"),
    ):
        path=run.verify(pins[f"labels/{month}/{suffix}.parquet"],run.stage2)
        run.load(db,table,path,columns,"reference_rows")
    ledger=run.verify(pins[f"labels/{month}/ledger.parquet"],run.stage2)
    with pq.ParquetFile(ledger) as file:
        population=file.metadata.num_rows
        run.reserve("ledger_rows",population)
        dispositions=reduce_batches(db,file.iter_batches(batch_size=262144,columns=LEDGER_COLUMNS.split(",")),run.guard.check)
    if sum(row[2] for row in dispositions) != population:
        raise ValueError("ledger dispositions differ")
    expected = sum(n for _,outcome,n in dispositions if outcome in ("COUNTED","OUT_OF_COHORT"))
    if db.execute("SELECT coalesce(sum(n),0) FROM pilot_counts").fetchone()[0] != expected:
        raise ValueError("countable endpoint total differs")
    verify_parity(db)
    outputs = {}
    for name in ("counts","masks"):
        p = directory/(name+".parquet")
        order = "bucket,station,direction"
        write_query(db, "SELECT * FROM pilot_"+name+" ORDER BY "+order,p,run.guard.check)
        outputs[name] = run.pin(p)
    record = dict(month=month, counts_and_masks_match=True, dispositions=dispositions, outputs=outputs)
    save_json(directory/"receipt.json",record)
    return record


def history_records(db, tables, first, last):
    counts,masks=tables
    return db.execute("""WITH observations AS (
        SELECT station,direction,bucket,sum(n)::BIGINT n
        FROM read_parquet(?) WHERE bucket>=?::DATE::TIMESTAMPTZ AND bucket<?::DATE::TIMESTAMPTZ GROUP BY ALL
      ), unavailable AS (
        SELECT DISTINCT station,direction,bucket FROM read_parquet(?)
        WHERE bucket>=?::DATE::TIMESTAMPTZ AND bucket<?::DATE::TIMESTAMPTZ
      ), merged AS (
        SELECT station,direction,bucket,n,unavailable.bucket IS NOT NULL masked
        FROM observations FULL JOIN unavailable USING(station,direction,bucket)
      )
      SELECT strftime(bucket,'%Y-%m-%d') AS event_day, station,direction,
        list(struct_pack(h:=date_part('hour',bucket)::INTEGER,n:=n,m:=masked) ORDER BY bucket) cells
      FROM merged GROUP BY ALL ORDER BY event_day,station,direction""", [counts,first,last,masks,first,last]).to_arrow_reader(batch_size=4096)


def export_history(run, db, ids, records):
    counts,masks=([row["outputs"][name]["path"] for row in records] for name in ("counts","masks"))
    unbounded=defaultdict(list)
    for station,direction in db.execute("""SELECT DISTINCT station,direction FROM read_parquet(?)
           WHERE bucket IS NULL ORDER BY ALL""",[masks]).fetchall():
        unbounded[station].append(direction)
    total={key:0 for key in DIRECTIONS}
    dates=set()
    def flush(day, packs):
        for shard,data in enumerate(packs):
            run.pack(f"history/{day}/{shard}.json",data)
        dates.add(day)
    # Scope has partial UTC days at the two boundaries.
    scope_first=date.fromisoformat(START[:10])
    scope_stop=date.fromisoformat(END[:10])+timedelta(days=1)
    periods=[scope_first+timedelta(days=i) for i in range(0,(scope_stop-scope_first).days,3)]
    periods.append(scope_stop)
    for first,last in zip(periods,periods[1:]):
        day=None
        packs=[{} for _ in range(8)]
        with history_records(db,(counts,masks),first,last) as reader:
            for batch in reader:
                for record in batch.to_pylist():
                    key=record["event_day"]
                    if day!=key:
                        if day is not None: flush(day,packs)
                        day,packs=key,[{} for _ in range(8)]
                    station,direction=record["station"],record["direction"]
                    cells=record["cells"]
                    total[direction]+=sum(c["n"] or 0 for c in cells)
                    packs[ids[station]][station]=packs[ids[station]].get(station,{})
                    packs[ids[station]][station][direction]=[[c["h"],c["n"],c["m"]] for c in cells]
        if day is not None: flush(day,packs)
    expected={direction:sum(n for r in records for d,o,n in r["dispositions"]
                            if d==direction and o in ("COUNTED","OUT_OF_COHORT")) for direction in DIRECTIONS}
    first_day=date.fromisoformat(START[:10])
    end_day=date.fromisoformat(END[:10])
    for i in range((end_day-first_day).days+1):
        missing=(first_day+timedelta(days=i)).isoformat()
        if missing not in dates: flush(missing,[{} for _ in range(8)])
    if total!=expected:
        raise ValueError(f"history export directional total differs: {total} vs {expected}")
    return dict(dates=sorted(dates),unbounded=dict(unbounded),totals=total)


def forecast_groups(batches):
    groups=defaultdict(dict)
    for batch in batches:
        for row in batch.to_pylist():
            origin=row["origin_utc"]
            lead=row["lead"]
            if lead is None or not 1<=lead<=24 or (row["target_start"]-origin).total_seconds()!=(lead-1)*3600:
                raise ValueError("invalid forecast target grid")
            key=(origin.strftime("%Y-%m-%dT%H:%M:%SZ"),row["source_station_id"],row["direction"])
            leads=groups[key]
            if lead in leads:
                raise ValueError("duplicate forecast lead")
            leads[lead]=row
    for (origin,station,direction),leads in sorted(groups.items()):
        if len(leads)!=24:
            raise ValueError("incomplete forecast grid")
        yield origin,station,direction,[leads[i] for i in range(1,25)]


def export_forecast(run, manifest, boundary, ids, cohort):
    dates=defaultdict(dict)
    current=None
    packs=[{} for _ in range(8)]
    rows=0
    eligible=0
    members=[v for k,v in sorted(manifest["outputs"].items()) if k.startswith("test_") and k.endswith(".parquet")]
    if len(members)!=92:
        raise ValueError("accepted forecast day partition count differs")

    def flush():
        for shard,data in enumerate(packs):
            for station,runs in data.items():
                for origin,series in runs.items():
                    if set(series)!=set(DIRECTIONS):
                        raise ValueError("incomplete direction pair")
                    hour=int(origin[11:13])
                    dates[station][current]=dates[station].get(current,0) | (1<<hour)
            run.pack(f"forecast/{current}/{shard}.json",data)

    for pin in members:
        path=run.verify(pin,boundary)
        with pq.ParquetFile(path) as file:
            count=file.metadata.num_rows
            if count!=115200:
                raise ValueError("accepted forecast partition population differs")
            run.reserve("forecast_rows",count)
            rows+=count
            for origin,station,direction,forecast_rows in forecast_groups(
                    file.iter_batches(batch_size=16384,columns=list(FORECAST_COLUMNS))):
                if station not in cohort or direction not in DIRECTIONS:
                    raise ValueError("unknown forecast station or direction")
                day=origin[:10]
                if current!=day:
                    if current is not None:
                        if day<=current: raise ValueError("forecast partitions overlap out of order")
                        flush()
                    current,packs=day,[{} for _ in range(8)]
                series=[]
                for row in forecast_rows:
                    if row["prediction_status"]!="AVAILABLE" or row["point"] is None:
                        raise ValueError("accepted forecast point unavailable")
                    if (row["label_status"]=="AVAILABLE") != (row["label"] is not None):
                        raise ValueError("forecast label status differs")
                    eligible+=row["label"] is not None
                    series.append([row[k] for k in ("point","lower","upper","label")])
                dest=packs[ids[station]].setdefault(station,{}).setdefault(origin,{})
                if direction in dest: raise ValueError("duplicate forecast trajectory")
                dest[direction]=series
    if current is not None: flush()
    if (rows,eligible,len(dates))!=(10598400,10543200,100):
        raise ValueError(f"forecast reconciliation differs: {(rows,eligible,len(dates))}")
    return dict(starts=dict(dates),rows=rows,evaluable=eligible)


def execute(run):
    root, work=run.root,run.work
    run.stage2=root/"data/v2/stage2/full_stage_20261101_v3"
    s2=read_pin(root,"stage2/stage2_v3_closure.json","accepted_manifest")
    s4=read_pin(root,"stage4/stage4_verdict.json","accepted_manifest")
    pilot=work.parent/"history_pilot_202511_v1"
    expected=run.auth["inputs"]
    if (s2["sha256"]!=expected["stage2"] or s4["sha256"]!=expected["stage4"]):
        raise ValueError("accepted manifest pins differ from authorization")
    ref=json.loads(run.verify(s2,run.stage2).read_text())
    stage4=Path(s4["path"]).resolve().parents[1]
    forecast=json.loads(run.verify(s4,stage4).read_text())
    if forecast["lineage"]["cohort"]!=ref["lineage"]["cohort_hash"]:
        raise ValueError("accepted cohort lineage differs")
    p=pilot/"pilot_receipt.json"
    old=json.loads(run.verify(dict(path=str(p),bytes=p.stat().st_size,sha256=expected["pilot"]),pilot).read_text())
    pilot_budget=json.loads((pilot/"budget.json").read_text())
    if (old["status"]!="PASS_LEDGER_PILOT_ONLY" or old["status"]!=pilot_budget["status"]
            or old["source_manifest_sha256"]!=s2["sha256"] or not old["counts_and_masks_match"]):
        raise ValueError("November pilot receipt differs")
    for pin in old["outputs"].values():
        pin["path"]=str(pilot/pin["path"])
        run.verify(pin,pilot)
    records=[dict(old,month="2025-11")]
    pins={k.replace(chr(92),"/"):v for k,v in ref["outputs"].items()}
    cohort_path=run.verify(pins["training_cohort.json"],run.stage2)
    cohort=sorted(json.loads(cohort_path.read_text())["source_station_ids"])
    months=sorted(k.split("/")[1] for k in pins if k.startswith("labels/") and k.endswith("/ledger.parquet"))
    if len(months)!=24 or len(set(months))!=24 or (months[0],months[-1])!=("2024-10","2026-09"):
        raise ValueError("source-month inventory differs")
    with connection(work) as db:
        metadata=run.verify(pins["source_id_observations.parquet"],run.stage2)
        run.load(db,"metadata",metadata,"source_station_id","reference_rows")
        db.execute("CREATE TEMP TABLE catalog AS SELECT DISTINCT source_station_id station FROM metadata")
        db.execute("CREATE TEMP TABLE cohort AS SELECT unnest(?::VARCHAR[]) station",[cohort])
        ids={station:i%8 for i,(station,) in enumerate(db.execute("SELECT station FROM catalog ORDER BY station").fetchall())}
        if len(ids)!=2674 or len(cohort)!=100 or not set(cohort)<=set(ids):
            raise ValueError("accepted catalog differs")
        for month in months:
            if month=="2025-11": continue
            replaced=run.budget.get("replacement",{}).get("month")==month
            directory=work/"months"/(month+"-replacement" if replaced else month)
            checkpoint=run.budget["months"].get(month)
            if checkpoint:
                record=json.loads(run.verify(checkpoint,work).read_text())
                if record["month"]!=month or not record["counts_and_masks_match"]:
                    raise ValueError("monthly checkpoint differs")
                for pin in record["outputs"].values(): run.verify(pin,work)
            else:
                directory.mkdir(parents=True,exist_ok=False)
                reserve_phase(run.guard,spill_bytes=GIB,output_bytes=128*1024**2)
                record=run.phase(directory.name,lambda:relations(db,run,pins,month,directory))
                run.budget["months"][month]=run.pin(directory/"receipt.json")
                run.persist()
                for table in ("reference_counts","reference_masks","pilot_counts","pilot_masks"):
                    db.execute("DROP TABLE "+table)
            records.append(record)
            print("Verified "+month,flush=True)
    with connection(work) as db:
        db.execute("SET preserve_insertion_order=false")
        reserve_phase(run.guard,spill_bytes=GIB,output_bytes=3*GIB)
        if run.adopt_history:
            retained=list((work/"web/history").glob("*/*.json"))
            if len(retained)!=731*8 or any(p.stat().st_size>8*1024**2 for p in retained):
                raise ValueError("retained history pack inventory differs")
            run.reserve("authentication_bytes",sum(p.stat().st_size for p in retained))
        history=run.phase("verify_retained_history" if run.adopt_history else "export_history_bounded",
                          lambda:export_history(run,db,ids,records))
    save_json(work/"history_checkpoint.json",dict(summary=history,packs=run.packs))
    prediction=run.phase("export_forecast_arrow",lambda:export_forecast(run,forecast,stage4,ids,set(cohort)))
    run.pack("catalog.json",dict(ids=ids,cohort=cohort,history=history,forecast=prediction,start=START,end=END,
                                 source_months=months,target="SOURCE_SNAPSHOT_RECORDED_IDS_V1"))
    run.phase("verify_export_hashes",run.verify_packs)
    save_json(work/"web"/"manifest.json",dict(format="EXPLORE_LOCAL_PACKS_V1",status="ACCEPTED",
        stage2=s2["sha256"],stage4=s4["sha256"],pilot=expected["pilot"],packs=run.packs,
        history=history["totals"],forecast_rows=prediction["rows"]))
    return dict(history=history["totals"],forecast_rows=prediction["rows"],forecast_evaluable=prediction["evaluable"],
                packs=len(run.packs),pack_bytes=run.pack_bytes,source_partitions=len(records))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization",required=True,type=Path)
    parser.add_argument("--resume",action="store_true")
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    work=root/"data/v2/stage7/history_full_v1"
    lease=work.parent/"history_full_v1.lock"
    with lease.open("x",encoding="utf-8") as f:
        f.write(str(os.getpid()))
    try:
        run=Run(root,work,args.authorization,resume=args.resume)
        try:
            run.guard.start()
            result=execute(run)
            run.budget.update(status="PASS_LOCAL_DATA_EXPORT",result=result)
        except BaseException as error:
            run.budget.update(status="STOPPED",reason=str(error))
            raise
        finally:
            run.guard.stop()
            run.budget["resources"]=run.guard.measurements()
            run.persist()
    finally:
        lease.unlink()


if __name__=="__main__":
    main()
