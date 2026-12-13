from dataclasses import asdict

import pyarrow as pa

from scripts.stage2_native_benchmark import COLUMNS
from src.v2.data.canonical import canonicalize
from src.v2.data.ingest import connection
from src.v2.data.station_geometry import coordinate_endpoints, month_locations


def test_coordinate_projection_keeps_endpoint_pairs_and_pinned_identity(tmp_path):
    def make(index, ride, **overrides):
        row = dict(ride_id=ride, started_at="2026-09-30 19:55:00", ended_at="2026-09-30 20:10:00",
                   start_station_id="001.02", end_station_id="B",
                   start_lat="40.74", start_lng="-73.99", end_lat="40.75", end_lng="-74.01")
        row.update(overrides)
        result = asdict(canonicalize(row, "2026-09", "x", "test.csv", "y", index))
        result["record_index"] = index
        return result
    rows = [make(1, "repeat"), make(2, "repeat"), make(3, "conflict"),
            make(4, "independent", start_lat="", end_lng=""),
            make(5, "", start_station_id=""), make(6, "dst", started_at="2025-11-02 01:30:00",
                  ended_at="2025-11-02 02:05:00")]
    columns = COLUMNS + ["start_lat","start_lng","end_lat","end_lng"]
    table = pa.Table.from_pylist(rows).select(columns)
    with connection(tmp_path) as db:
        db.register("raw", table)
        db.execute("""CREATE TABLE exceptional_identity(ride VARCHAR,first_row BIGINT,conflict BOOLEAN);
            INSERT INTO exceptional_identity VALUES ('repeat',1,false),('conflict',3,true)""")
        db.execute("CREATE TABLE classified AS " + coordinate_endpoints())
        statuses = db.execute("""SELECT record_index,direction,station,latitude,longitude,geometry_status,
               strftime(instant,'%Y-%m') FROM classified ORDER BY record_index,direction""").fetchall()
    assert len(statuses) == 12
    assert statuses[:2] == [
        (1,"arrivals","B",40.75,-74.01,"QUALIFYING","2026-10"),
        (1,"departures","001.02",40.74,-73.99,"QUALIFYING","2026-09"),
    ]
    assert [row[5] for row in statuses[2:6]] == ["EXACT_DUPLICATE"]*2+["CONFLICTING_RIDE_ID"]*2
    assert [row[5] for row in statuses[6:]] == [
        "MISSING_COORDINATE_PAIR","MISSING_COORDINATE_PAIR","UNRESOLVED_RIDE_ID",
        "MISSING_STATION_ID","QUALIFYING","TEMPORAL_UNCERTAINTY",
    ]


def test_location_requires_distinct_trips_and_keeps_observed_pair(tmp_path):
    with connection(tmp_path) as db:
        db.execute("""CREATE TABLE coordinate_observations(
            station VARCHAR,instant TIMESTAMPTZ,record_index BIGINT,
            direction VARCHAR,latitude DOUBLE,longitude DOUBLE,geometry_status VARCHAR);
            INSERT INTO coordinate_observations VALUES
              ('A','2026-09-01 05:00:00Z',1,'arrivals',40.7400,-74.0000,'QUALIFYING'),
              ('A','2026-09-02 05:00:00Z',2,'arrivals',40.7401,-74.0000,'QUALIFYING'),
              ('A','2026-09-02 05:10:00Z',3,'departures',40.7400,-73.9999,'QUALIFYING'),
              ('A','2026-10-01 05:00:00Z',4,'arrivals',40.7480,-74.0000,'QUALIFYING'),
              ('B','2026-09-01 05:00:00Z',1,'departures',40.7400,-74.0000,'QUALIFYING'),
              ('B','2026-09-02 05:00:00Z',2,'departures',40.7400,-74.0000,'QUALIFYING'),
              ('B','2026-09-02 05:10:00Z',3,'arrivals',40.7450,-74.0000,'QUALIFYING'),
              ('C','2026-09-01 05:00:00Z',5,'arrivals',40.7400,-74.0000,'QUALIFYING'),
              ('C','2026-09-01 05:00:00Z',5,'departures',40.7400,-74.0000,'QUALIFYING'),
              ('C','2026-09-02 05:00:00Z',6,'arrivals',40.7400,-74.0000,'QUALIFYING')""")
        db.execute("CREATE TABLE locations AS " + month_locations())
        results = db.execute("""SELECT station,CAST(event_month AS VARCHAR),occurrences,days,status,
            point.latitude,point.longitude,point.record_index FROM locations ORDER BY station,event_month""").fetchall()
    assert results == [
        ("A","2026-09-01",3,2,"SOURCE_REPORTED_LOCAL_PREVIEW",40.74,-74.0,1),
        ("A","2026-10-01",1,1,"INSUFFICIENT_SUPPORT",None,None,None),
        ("B","2026-09-01",3,2,"AMBIGUOUS",None,None,None),
        ("C","2026-09-01",2,2,"INSUFFICIENT_SUPPORT",None,None,None),
    ]



def test_guarded_pilot_pins_one_pass_and_reusable_shards(tmp_path, monkeypatch):
    import hashlib
    import json

    import pyarrow.parquet as pq
    import pytest

    from scripts import stage7_coordinate_pilot as pilot
    from src.v2.data.station_hour import contract_hash

    stage1 = tmp_path / "data/v2/stage1"
    stage2 = tmp_path / "data/v2/stage2/full_stage_20261101_v3"
    stage1.mkdir(parents=True)
    stage2.mkdir(parents=True)

    def pin(path):
        payload = path.read_bytes()
        return dict(path=str(path),bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest())

    def write(name, value):
        name.write_text(json.dumps(value),encoding="utf-8")
        return pin(name)

    rows=[]
    for index,day in enumerate((1,1,2),start=1):
        trip=dict(ride_id=str(index), started_at=f"2026-09-{day:02} 09:00:00",
            ended_at=f"2026-09-{day:02} 09:10:00",start_station_id="6140.05",end_station_id="6233.04",
            start_lat="40.74",start_lng="-73.99",end_lat="40.75",end_lng="-74.01")
        raw=asdict(canonicalize(trip,"2026-09","x","test.csv","y",index))
        raw["record_index"]=index
        rows.append(raw)
    source=stage1/"source.parquet"
    from src.v2.contracts.trip import arrow_schema

    schema = arrow_schema().append(pa.field("record_index",pa.int64()))
    pq.write_table(pa.Table.from_pylist(rows,schema=schema),source)
    source_pin=pin(source)
    earlier=stage1/"august.parquet"
    pq.write_table(pa.Table.from_pylist([dict(rows[0], record_index=4)],schema=schema), earlier)
    earlier_pin=pin(earlier)
    earlier_manifest=write(stage1/"august-manifest.json",dict(
        source_month="2026-08",objects=[earlier_pin],parent=None))
    stage1_pin=write(stage1/"manifest.json",dict(
        source_month="2026-09",objects=[source_pin],parent=earlier_manifest))
    stage2_pin=write(stage2/"manifest.json",{})
    decisions={}
    identity_pin=write(stage2/"identity_proof.json",dict(decisions=decisions,proof=dict(
        root=stage1_pin["sha256"],complete=True,exhaustive_predicates=[dict(eof=True) for _ in range(24)],
        keys=0,decisions_hash=contract_hash(decisions))))
    budget_pin=write(stage2/"budget.json",dict(accepted_manifest_sha256=stage2_pin["sha256"],
                                                   identity_checkpoint=identity_pin))
    grant=tmp_path/"grant.json"
    work=tmp_path/"data/v2/stage7/coordinate_pilot_202609_v1"
    work.parent.mkdir(parents=True)
    write(grant,dict(status="PROPOSED"))
    with pytest.raises(ValueError,match="owner-approved"):
        pilot.run(tmp_path,work,grant)
    assert not work.exists()

    monkeypatch.setattr(pilot,"ROWS",3)
    write(grant,dict(status="OWNER_APPROVED",scope=pilot.SCOPE,limits=pilot.LIMITS,policy=pilot.POLICY,
        inputs=dict(stage1_manifest=stage1_pin,stage2_manifest=stage2_pin,stage2_budget=budget_pin,
                    identity_checkpoint=identity_pin,source=source_pin)))
    pilot.run(tmp_path,work,grant)
    result=json.loads((work/"pilot_receipt.json").read_text())
    budget=json.loads((work/"budget.json").read_text())
    assert result["status"]==budget["status"]=="PASS_COORDINATE_PILOT_ONLY"
    assert (budget["source_rows"],budget["endpoint_projections"])==(3,6)
    assert result["coverage"]==[["2026-09","SOURCE_REPORTED_LOCAL_PREVIEW",2]]
    assert [r["point"]["latitude"] for r in result["samples"]]==[40.74,40.75]
    for name,pinned in result["outputs"].items():
        assert pin(work/name)["sha256"]==pinned["sha256"]
    checkpoint=json.loads((work/"extraction_checkpoint.json").read_text())
    assert checkpoint["source_rows"]==3 and checkpoint["source"]==source_pin
    assert budget["extraction_checkpoint"]==result["outputs"]["extraction_checkpoint.json"]
    with pytest.raises(FileExistsError):
        pilot.run(tmp_path,work,grant)

    from scripts import stage7_coordinate_expansion as expansion

    catalog_path=tmp_path/"data/v2/stage7/history_full_v1/web/catalog.json"
    catalog_path.parent.mkdir(parents=True)
    catalog=write(catalog_path,dict(ids={"6140.05":0,"6233.04":1}))
    inventory_path=tmp_path/"inventory.json"
    inventory=write(inventory_path,dict(
        status="METADATA_PREFLIGHT_ONLY",authoritative_root=stage1_pin["sha256"],
        identity_checkpoint=identity_pin,september_receipt=pin(work/"pilot_receipt.json"),
        september_checkpoint=pin(work/"extraction_checkpoint.json"),
        remaining=dict(source_rows=1,source_bytes=earlier_pin["bytes"]),
        months=[dict(source_month="2026-09",action="REUSE_PILOT_SHARDS",rows=3,
                     source=source_pin,manifest=stage1_pin),
                dict(source_month="2026-08",action="ONE_PROJECTED_PASS",rows=1,
                     source=earlier_pin,manifest=earlier_manifest)]))
    monkeypatch.setattr(expansion,"SOURCE_MONTHS",("2026-09","2026-08"))
    monkeypatch.setattr(expansion,"LIMITS",dict(expansion.LIMITS,source_rows=1,endpoint_projections=2))
    expansion_auth=tmp_path/"expansion.json"
    write(expansion_auth,dict(status="OWNER_APPROVED",scope=expansion.SCOPE,policy=expansion.POLICY,
        limits=expansion.LIMITS,inventory_sha256=inventory["sha256"],accepted_catalog=catalog))
    expansion_work=work.parent/"expansion"
    with monkeypatch.context() as fault:
        def interrupted_merge(*args):
            raise ValueError("synthetic expansion merge interruption")
        fault.setattr(expansion,"catalog_packs",interrupted_merge)
        with pytest.raises(ValueError,match="merge interruption"):
            expansion.run(tmp_path,expansion_work,expansion_auth,inventory_path)
    stopped=json.loads((expansion_work/"budget.json").read_bytes())
    assert stopped["status"]=="STOPPED" and stopped["source_rows"]==1
    with monkeypatch.context() as recovery:
        def forbid_reparse(*args):
            pytest.fail("checkpoint recovery attempted a new source projection")
        recovery.setattr(expansion,"project_month",forbid_reparse)
        expansion.run(tmp_path,expansion_work,expansion_auth,inventory_path,resume=True)
    assert not (expansion_work/"resume.lock").exists()
    accepted=json.loads((expansion_work/"web/manifest.json").read_bytes())
    expansion_budget=json.loads((expansion_work/"budget.json").read_bytes())
    assert accepted["status"]==expansion_budget["status"]=="PASS_LOCAL_COORDINATE_CATALOG"
    assert (expansion_budget["source_rows"],expansion_budget["endpoint_projections"])==(1,2)
    assert expansion_budget["authentication_bytes"]>stopped["authentication_bytes"]
    assert expansion_budget["prior_stops"][0]["reason"]=="synthetic expansion merge interruption"
    assert expansion_budget["resources"]["runtime_seconds"]>=stopped["resources"]["runtime_seconds"]
    assert accepted["coverage"]["2026-09"]["SOURCE_REPORTED_LOCAL_PREVIEW"]==2
    assert not (expansion_work/"2026-09").exists()

    def fail_after_extraction(*args):
        raise ValueError("synthetic summary interruption")

    monkeypatch.setattr(pilot,"summarize_shards",fail_after_extraction)
    interrupted=tmp_path/"interrupted"
    with pytest.raises(ValueError,match="synthetic summary interruption"):
        pilot.run(tmp_path,interrupted,grant)
    failed=json.loads((interrupted/"budget.json").read_text())
    assert failed["status"]=="STOPPED" and failed["source_rows"]==3
    assert pin(interrupted/"extraction_checkpoint.json")["sha256"]==failed["extraction_checkpoint"]["sha256"]
    assert not (interrupted/"pilot_receipt.json").exists()


def test_event_month_reducer_combines_shards_before_applying_support(tmp_path):
    from datetime import date

    from src.v2.data.station_geometry import merge_location_shard

    with connection(tmp_path) as db:
        db.execute("""CREATE TABLE fixture(station VARCHAR, instant TIMESTAMPTZ,
            record_index BIGINT, direction VARCHAR, latitude DOUBLE, longitude DOUBLE,
            geometry_status VARCHAR, source_month VARCHAR);
            INSERT INTO fixture VALUES
                ('A','2026-09-01 01:00:00Z',1,'arrivals',40.74,-74.0,'QUALIFYING','2026-08'),
                ('A','2026-09-02 01:00:00Z',2,'departures',40.74,-74.0,'QUALIFYING','2026-09'),
                ('A','2026-09-02 02:00:00Z',3,'arrivals',40.74,-74.0,'QUALIFYING','2026-09'),
                ('A','2026-10-01 00:00:00Z',4,'arrivals',41.00,-74.0,'QUALIFYING','2026-09')""")
        for source_month in ("2026-08", "2026-09"):
            db.execute(f"""COPY (SELECT * EXCLUDE (source_month) FROM fixture
                WHERE source_month='{source_month}') TO '{(tmp_path / (source_month + ".parquet")).as_posix()}'
                (FORMAT PARQUET)""")
        shards = sorted(tmp_path.glob("*.parquet"))
        september = merge_location_shard(db, shards, date(2026, 9, 1))
        october = merge_location_shard(db, shards, date(2026, 10, 1))
        assert merge_location_shard(db, shards[::-1], date(2026, 9, 1)) == september
    assert len(september) == 1
    assert september[0]["status"] == "SOURCE_REPORTED_LOCAL_PREVIEW"
    assert (september[0]["occurrences"], september[0]["days"]) == (3, 2)
    assert september[0]["point"]["record_index"] == 1
    assert len(october) == 1
    assert october[0]["status"] == "INSUFFICIENT_SUPPORT"
    assert october[0]["point"] is None


def test_browser_locations_report_missing_pins_without_exposing_provenance():
    from datetime import date

    import pytest

    from src.v2.data.station_geometry import browser_location_month

    month = date(2026, 9, 1)
    representative = dict(latitude=40.74, longitude=-74.0, record_index=123, direction="arrivals")
    mapped = dict(station="001.02", event_month=month, status="SOURCE_REPORTED_LOCAL_PREVIEW",
                  point=representative, observations=4, occurrences=3, days=2, radius_metres=0.0)
    ambiguous = dict(mapped, station="B", point=None, status="AMBIGUOUS", radius_metres=90.0)
    args = ({"001.02", "B", "C", "D"}, month, [mapped, ambiguous], {"C", "001.02"})
    pack = browser_location_month(*args)
    assert pack["month"] == "2026-09"
    assert pack["coverage"] == {"SOURCE_REPORTED_LOCAL_PREVIEW": 1, "AMBIGUOUS": 1,
                                "NO_USABLE_PAIR": 1, "NO_OBSERVATION": 1}
    assert pack["stations"] == {
        "001.02": dict(status="SOURCE_REPORTED_LOCAL_PREVIEW", point=[40.74, -74.0],
                       observations=4, occurrences=3, days=2, radius_metres=0.0),
        "B": dict(status="AMBIGUOUS", observations=4, occurrences=3, days=2, radius_metres=90.0),
        "C": dict(status="NO_USABLE_PAIR"),
    }
    assert pack["default_status"] == "NO_OBSERVATION"
    with pytest.raises(ValueError, match="duplicate"):
        browser_location_month(args[0], month, [mapped, mapped], set())
    with pytest.raises(ValueError, match="event month"):
        browser_location_month(args[0], date(2026, 10, 1), [mapped], set())


def test_expansion_preflight_refuses_unapproved_or_mutated_inventory(tmp_path, monkeypatch):
    import hashlib
    import json

    import pytest

    from scripts import stage7_coordinate_expansion as expansion

    inventory = {
        "status": "METADATA_PREFLIGHT_ONLY",
        "months": [
            {"source_month": "2026-09", "action": "REUSE_PILOT_SHARDS", "rows": 3,
             "source": {"bytes": 30}},
            {"source_month": "2026-08", "action": "ONE_PROJECTED_PASS", "rows": 5,
             "source": {"bytes": 50}},
        ],
        "remaining": {"source_rows": 5, "source_bytes": 50},
    }
    monkeypatch.setattr(expansion, "SOURCE_MONTHS", ("2026-08", "2026-09"))
    limits = dict(expansion.LIMITS, source_rows=5, endpoint_projections=10)
    monkeypatch.setattr(expansion, "LIMITS", limits)
    inputs = tmp_path / "inputs.json"
    auth = tmp_path / "authorization.json"
    inputs.write_text(json.dumps(inventory), encoding="utf-8")
    grant = dict(scope=expansion.SCOPE, status="PROPOSED", limits=limits, policy=expansion.POLICY,
                 inventory_sha256=hashlib.sha256(inputs.read_bytes()).hexdigest())
    auth.write_text(json.dumps(grant), encoding="utf-8")
    with pytest.raises(ValueError, match="owner-approved"):
        expansion.load_grant(auth, tmp_path / "missing.json")
    grant["status"] = "OWNER_APPROVED"
    auth.write_text(json.dumps(grant), encoding="utf-8")
    assert expansion.load_grant(auth, inputs)[1] == inventory
    inputs.write_text("{}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="inventory hash"):
        expansion.load_grant(auth, inputs)
    inventory["months"][0]["action"] = "ONE_PROJECTED_PASS"
    inputs.write_text(json.dumps(inventory), encoding="utf-8")
    grant["inventory_sha256"] = hashlib.sha256(inputs.read_bytes()).hexdigest()
    auth.write_text(json.dumps(grant), encoding="utf-8")
    with pytest.raises(ValueError, match="September"):
        expansion.load_grant(auth, inputs)


def test_expansion_projection_charges_one_pass_and_pins_checkpoint(tmp_path):
    import hashlib
    import json

    import pyarrow.parquet as pq
    import pytest

    from scripts.stage7_coordinate_expansion import project_month
    from src.v2.contracts.trip import arrow_schema

    trip = dict(ride_id="r", started_at="2026-08-31 19:55:00", ended_at="2026-08-31 20:10:00",
                start_station_id="A", end_station_id="B",
                start_lat="40.74", start_lng="-74", end_lat="40.75", end_lng="-74.01")
    row = asdict(canonicalize(trip, "2026-08", "x", "x.csv", "y", 1))
    row["record_index"] = 1
    source = tmp_path / "source.parquet"
    pq.write_table(pa.Table.from_pylist([row], schema=arrow_schema().append(pa.field("record_index", pa.int64()))),
                   source)
    item = dict(source_month="2026-08", rows=1, action="ONE_PROJECTED_PASS",
                source=dict(path=str(source), bytes=source.stat().st_size,
                            sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    events = []
    def verify(pin, boundary):
        assert boundary == tmp_path and pin == item["source"]
        events.append(("verify", pin["bytes"]))
        return source

    def reserve(**charges):
        events.append(charges)

    work = tmp_path / "month"
    with connection(tmp_path) as db:
        db.execute("CREATE TEMP TABLE exceptional_identity(ride VARCHAR,first_row BIGINT,conflict BOOLEAN)")
        checkpoint = project_month(db, item, work, tmp_path, verify, reserve, lambda: None)
        with pytest.raises(FileExistsError):
            project_month(db, item, work, tmp_path, verify, reserve, lambda: None)
        with pytest.raises(ValueError, match="projected pass"):
            project_month(db, dict(item, action="REUSE_PILOT_SHARDS"), tmp_path / "reused",
                          tmp_path, verify, reserve, lambda: None)
    assert events[:2] == [("verify", item["source"]["bytes"]), dict(source_rows=1, endpoint_projections=2)]
    assert len(events) == 3 and events[2]["authentication_bytes"] > 0
    assert checkpoint == json.loads((work / "extraction_checkpoint.json").read_text())
    assert checkpoint["source_rows"] == 1 and checkpoint["source"] == item["source"]
    assert checkpoint["endpoint_dispositions"] == [["arrivals", "QUALIFYING", 1],
                                                     ["departures", "QUALIFYING", 1]]
    assert all(hashlib.sha256((work / name).read_bytes()).hexdigest() == pin["sha256"]
               for name, pin in checkpoint["outputs"].items())


def test_expansion_catalog_merges_event_months_and_reconciles_all_points(tmp_path):
    from datetime import date

    import pyarrow.parquet as pq
    import pytest

    from scripts.stage7_coordinate_expansion import catalog_packs

    columns = dict(station=["A", "A", "A", "A"], record_index=[1, 2, 3, 4],
                   direction=["arrivals"]*4, latitude=[40.74]*4, longitude=[-74.0]*4,
                   geometry_status=["QUALIFYING"]*4)
    from datetime import datetime, timezone
    points = pa.table(dict(columns, instant=[datetime(2026, month, day, tzinfo=timezone.utc)
                                             for month, day in [(9, 1), (9, 2), (9, 2), (10, 1)]]))
    paths = [tmp_path / "august.parquet", tmp_path / "september.parquet"]
    pq.write_table(points.slice(0, 1), paths[0])
    pq.write_table(points.slice(1), paths[1])
    with connection(tmp_path) as db:
        packs, outside = catalog_packs(db, {"A", "B"}, {"00": paths}, {("B", "2026-09")},
                                      [date(2026, 9, 1)], 4, lambda: None)
        with pytest.raises(ValueError, match="qualifying observations"):
            catalog_packs(db, {"A", "B"}, {"00": paths}, set(),
                          [date(2026, 9, 1)], 5, lambda: None)
    assert outside == {"2026-10": {"observations": 1, "ids": 1}}
    assert packs["2026-09"]["stations"]["A"]["point"] == [40.74, -74.0]
    assert packs["2026-09"]["stations"]["B"] == {"status": "NO_USABLE_PAIR"}
