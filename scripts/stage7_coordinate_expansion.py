"""Authorization and pinned input preflight for Stage 7 coordinate expansion."""
import argparse
from collections import defaultdict
from datetime import date
from pathlib import Path
import shutil

import psutil

import hashlib
import json

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from scripts.stage7_coordinate_pilot import GIB, POLICY, extract
from src.v2.data.cached_batches import SampledResourceGuard
from src.v2.data.collections import _authenticate
from src.v2.data.ingest import connection
from src.v2.data.station_geometry import browser_location_month, merge_location_shard
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase

SCOPE = "STAGE7_COORDINATE_EXPANSION_V1"
LIMITS = dict(seconds=5400, source_rows=87_103_139, endpoint_projections=174_206_278,
              authentication_bytes=20*GIB, rss_bytes=2*GIB, disk_bytes=6*GIB,
              free_disk_bytes=10*GIB, launch_ram_bytes=GIB, running_ram_bytes=GIB//2,
              native_memory_bytes=512*1024**2, spill_bytes=GIB, workers=1)
SOURCE_MONTHS = tuple(
    f"{year}-{month:02d}"
    for year, low, high in ((2026, 1, 9), (2025, 1, 12), (2024, 10, 12))
    for month in range(high, low-1, -1)
)


def load_grant(authorization_path, inventory_path):
    authorization = authorization_path.read_bytes()
    grant = json.loads(authorization)
    if (grant.get("scope"), grant.get("status"), grant.get("limits"), grant.get("policy")) != (
            SCOPE, "OWNER_APPROVED", LIMITS, POLICY):
        raise ValueError("exact owner-approved coordinate expansion grant required")
    payload = inventory_path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != grant.get("inventory_sha256"):
        raise ValueError("expansion input inventory hash differs from grant")
    inventory = json.loads(payload)
    months = inventory["months"]
    if (inventory.get("status") != "METADATA_PREFLIGHT_ONLY"
            or sorted(item["source_month"] for item in months) != sorted(SOURCE_MONTHS)):
        raise ValueError("expansion input inventory does not cover the approved months")
    if months[0]["source_month"] != "2026-09" or months[0]["action"] != "REUSE_PILOT_SHARDS" or any(
            item["action"] != "ONE_PROJECTED_PASS" for item in months[1:]):
        raise ValueError("September must reuse its checkpoint and each other month gets one pass")
    rows = sum(item["rows"] for item in months[1:])
    source_bytes = sum(item["source"]["bytes"] for item in months[1:])
    if (rows != LIMITS["source_rows"] or 2*rows != LIMITS["endpoint_projections"]
            or source_bytes >= LIMITS["authentication_bytes"]
            or inventory["remaining"] != dict(source_rows=rows, source_bytes=source_bytes)):
        raise ValueError("expansion inventory exceeds or differs from the grant")
    return authorization, inventory


def project_month(db, item, work, source_root, verify, reserve, check):
    """Charge a new source pass and retain a proof before advancing the schedule."""
    if item["action"] != "ONE_PROJECTED_PASS":
        raise ValueError("source month does not have a projected pass")
    work.mkdir(exist_ok=False)
    source = verify(item["source"], source_root)
    rows = item["rows"]
    reserve(source_rows=rows, endpoint_projections=2*rows)
    seen, dispositions, without_pair = extract(db, source, work, check)
    if seen != rows or any(sum(n for (d, _), n in dispositions.items() if d == direction) != rows
                           for direction in ("departures", "arrivals")):
        raise ValueError("source month population or directions do not reconcile")

    missing = work / "observations_without_pair.json"
    save_json(missing, sorted(without_pair))
    paths = [missing, *sorted((work / "points").glob("*.parquet"))]
    sizes = {path: path.stat().st_size for path in paths}
    reserve(authentication_bytes=sum(sizes.values()))
    outputs = {path.relative_to(work).as_posix(): dict(bytes=sizes[path], sha256=digest(path, check))
               for path in paths}
    checkpoint = dict(status="PASS_EXTRACTED_POINTS_ONLY", source_month=item["source_month"],
                      source=item["source"], source_rows=seen,
                      endpoint_dispositions=[[direction, status, n]
                                             for (direction, status), n in sorted(dispositions.items())],
                      outputs=outputs)
    save_json(work / "extraction_checkpoint.json", checkpoint)
    return checkpoint


def catalog_packs(db, ids, shards, without_pair, months, qualifying, check):
    locations = defaultdict(list)
    for paths in shards.values():
        check()
        dates = db.execute("""SELECT DISTINCT date_trunc('month',instant)::DATE
            FROM read_parquet(?, hive_partitioning=false) ORDER BY 1""",
                           [[str(path) for path in paths]]).fetchall()
        for (month,) in dates:
            check()
            locations[month].extend(merge_location_shard(db, paths, month))
    if sum(row["observations"] for group in locations.values() for row in group) != qualifying:
        raise ValueError("event-month merge lost or added qualifying observations")

    missing = defaultdict(set)
    for station, month in without_pair:
        missing[date.fromisoformat(month+"-01")].add(station)
    packs = {month.strftime("%Y-%m"): browser_location_month(ids, month, locations.pop(month, []),
                                                            missing.pop(month, set()))
             for month in months}
    outside = {month.strftime("%Y-%m"): dict(
        observations=sum(row["observations"] for row in locations[month]),
        ids=len({row["station"] for row in locations[month]} | missing[month]))
        for month in sorted(locations.keys() | missing.keys())}
    return packs, outside


def run(root, work, authorization_path, inventory_path, *, resume=False):
    authorization, inventory = load_grant(authorization_path, inventory_path)
    if not resume:
        return _run(root, work, authorization, inventory, resume=False)
    lock = work / "resume.lock"
    lock.mkdir(exist_ok=False)
    try:
        return _run(root, work, authorization, inventory, resume=True)
    finally:
        lock.rmdir()


def _run(root, work, authorization, inventory, *, resume):
    grant = json.loads(authorization)
    reserve_disk = LIMITS["free_disk_bytes"] + (0 if resume else LIMITS["disk_bytes"])
    if (shutil.disk_usage(work.parent).free < reserve_disk
            or psutil.virtual_memory().available < LIMITS["launch_ram_bytes"]):
        raise ValueError("insufficient expansion launch reserves")

    budget_path = work / "budget.json"
    authority = hashlib.sha256(authorization).hexdigest()
    runner = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    prior = None
    if resume:
        budget = json.loads(budget_path.read_bytes())
        if (budget["status"] != "STOPPED" or budget["authorization_sha256"] != authority
                or budget["runner_sha256"] != runner
                or (work / "authorization.json").read_bytes() != authorization
                or (work / "resource_stop.json").exists() or (work / "web").exists()):
            raise ValueError("expansion recovery requires a stopped compatible run before publication")
        completed = [item for item in inventory["months"][1:]
                     if item["source_month"] in budget["checkpoints"]]
        rows = sum(item["rows"] for item in completed)
        if (rows != budget["source_rows"] or 2*rows != budget["endpoint_projections"]
                or any((work / item["source_month"]).exists()
                       and item["source_month"] not in budget["checkpoints"]
                       for item in inventory["months"][1:])):
            raise ValueError("uncharged or uncheckpointed source work blocks recovery")
        prior = budget["resources"]
        budget.setdefault("prior_stops", []).append(dict(reason=budget.pop("reason"), resources=prior))
        budget["status"] = "RUNNING"
    else:
        work.mkdir(exist_ok=False)
        (work / "authorization.json").write_bytes(authorization)
        budget = dict(status="RUNNING", authorization_sha256=authority,
                      source_rows=0, endpoint_projections=0, authentication_bytes=0,
                      checkpoints={}, runner_sha256=runner)
    remaining_seconds = LIMITS["seconds"] - (prior["runtime_seconds"] if prior else 0)
    if remaining_seconds <= 0:
        raise ValueError("no approved expansion runtime remains")
    save_json(budget_path, budget)
    guard = SampledResourceGuard(work, max_seconds=remaining_seconds, max_rss=LIMITS["rss_bytes"],
                                 max_disk=LIMITS["disk_bytes"], min_free=LIMITS["free_disk_bytes"],
                                 min_available_ram=LIMITS["running_ram_bytes"])

    def reserve(**charges):
        guard.check()
        if any(budget[key]+amount > LIMITS[key] for key, amount in charges.items()):
            raise ValueError("coordinate expansion reservation exceeds grant")
        for key, amount in charges.items():
            budget[key] += amount
        save_json(budget_path, budget)

    def verify(pin, boundary):
        reserve(authentication_bytes=pin["bytes"])
        return _authenticate(pin, boundary, guard.check)

    def pin(path):
        size = path.stat().st_size
        reserve(authentication_bytes=size)
        return dict(bytes=size, sha256=digest(path, guard.check))

    stage1 = root / "data/v2/stage1"
    stage2 = root / "data/v2/stage2/full_stage_20261101_v3"
    pilot = root / "data/v2/stage7/coordinate_pilot_202609_v1"
    history = root / "data/v2/stage7/history_full_v1/web"
    shards = defaultdict(list)
    without_pair = set()
    dispositions = {}

    def collect(directory, checkpoint, item, *, authenticate):
        month = item["source_month"]
        if (checkpoint["status"] != "PASS_EXTRACTED_POINTS_ONLY" or checkpoint["source"] != item["source"]
                or checkpoint["source_rows"] != item["rows"]):
            raise ValueError("source extraction checkpoint differs from approved inventory")
        for relative, proof in checkpoint["outputs"].items():
            path = directory / relative
            if authenticate:
                path = verify(dict(proof, path=str(path)), directory)
            if relative == "observations_without_pair.json":
                without_pair.update(map(tuple, json.loads(path.read_bytes())))
            elif Path(relative).parent == Path("points") and path.suffix == ".parquet":
                shards[path.stem].append(path)
            else:
                raise ValueError("unexpected coordinate checkpoint output")
        dispositions[month] = checkpoint["endpoint_dispositions"]
        if any(sum(n for d, _, n in dispositions[month] if d == direction) != item["rows"]
               for direction in ("arrivals", "departures")):
            raise ValueError("coordinate checkpoint direction does not reconcile")

    try:
        guard.start()
        catalog = json.loads(verify(grant["accepted_catalog"], history).read_bytes())
        ids = set(catalog["ids"])
        proof = json.loads(verify(inventory["identity_checkpoint"], stage2).read_bytes())
        decisions = proof["decisions"]
        identity = proof["proof"]
        if (identity["root"] != inventory["authoritative_root"] or not identity["complete"]
                or len(identity["exhaustive_predicates"]) != 24
                or not all(p["eof"] for p in identity["exhaustive_predicates"])
                or identity["keys"] != len(decisions)
                or identity["decisions_hash"] != contract_hash(decisions)):
            raise ValueError("accepted identity proof differs from inventory")

        items = inventory["months"]
        if items[0]["manifest"]["sha256"] != inventory["authoritative_root"]:
            raise ValueError("manifest chain root differs from identity proof")
        for i, item in enumerate(items):
            manifest = json.loads(verify(item["manifest"], stage1).read_bytes())
            parent = items[i+1]["manifest"] if i+1 < len(items) else None
            actual_parent = manifest["parent"]
            if (manifest["source_month"] != item["source_month"] or manifest["objects"] != [item["source"]]
                    or (actual_parent and actual_parent["sha256"]) != (parent and parent["sha256"])):
                raise ValueError("manifest chain differs from approved inventory")
        receipt = json.loads(verify(inventory["september_receipt"], pilot).read_bytes())
        checkpoint = json.loads(verify(inventory["september_checkpoint"], pilot).read_bytes())
        if (receipt["status"] != "PASS_COORDINATE_PILOT_ONLY"
                or checkpoint["identity_checkpoint"] != inventory["identity_checkpoint"]):
            raise ValueError("September pilot proof differs from approved inventory")
        collect(pilot, checkpoint, items[0], authenticate=True)
        budget["checkpoints"][items[0]["source_month"]] = inventory["september_checkpoint"]
        save_json(budget_path, budget)

        with connection(work) as db:
            db.execute("CREATE TEMP TABLE exceptional_identity(ride VARCHAR,first_row BIGINT,conflict BOOLEAN)")
            if decisions:
                db.executemany("INSERT INTO exceptional_identity VALUES (?,?,?)",
                               [(ride, *record) for ride, record in decisions.items()])
            for item in items[1:]:
                month = item["source_month"]
                directory = work / month
                existing = budget["checkpoints"].get(month)
                if existing:
                    path = verify(dict(existing, path=str(directory / "extraction_checkpoint.json")), directory)
                    checkpoint = json.loads(path.read_bytes())
                    collect(directory, checkpoint, item, authenticate=True)
                else:
                    reserve_phase(guard, spill_bytes=LIMITS["spill_bytes"], output_bytes=512*1024**2)
                    checkpoint = project_month(db, item, directory, stage1, verify, reserve, guard.check)
                    collect(directory, checkpoint, item, authenticate=False)
                    budget["checkpoints"][month] = pin(directory / "extraction_checkpoint.json")
                    save_json(budget_path, budget)

            qualifying = sum(n for rows in dispositions.values() for _, reason, n in rows if reason == "QUALIFYING")
            reserve_phase(guard, spill_bytes=LIMITS["spill_bytes"], output_bytes=64*1024**2)
            packs, outside = catalog_packs(db, ids, shards, without_pair,
                                           [date.fromisoformat(month+"-01") for month in SOURCE_MONTHS],
                                           qualifying, guard.check)
        output = work / "web"
        output.mkdir()
        outputs = {}
        for month, pack in packs.items():
            path = output / (month+".json")
            save_json(path, pack)
            outputs[path.name] = pin(path)
        guard.check()
        save_json(output / "manifest.json", dict(
            status="PASS_LOCAL_COORDINATE_CATALOG", format="STAGE7_LOCAL_COORDINATE_PACKS_V1",
            public_display_rights="NOT_VERIFIED", policy=POLICY, source_root=inventory["authoritative_root"],
            history_catalog_sha256=grant["accepted_catalog"]["sha256"], packs=outputs,
            coverage={month: pack["coverage"] for month, pack in packs.items()}, out_of_scope=outside,
            endpoint_dispositions=dispositions))
        budget["status"] = "PASS_LOCAL_COORDINATE_CATALOG"
    except BaseException as exc:
        budget.update(status="STOPPED", reason=str(exc))
        raise
    finally:
        guard.stop()
        measurements = guard.measurements()
        if prior:
            measurements["runtime_seconds"] += prior["runtime_seconds"]
            for key in ("peak_additional_disk_bytes", "peak_rss_bytes"):
                measurements[key] = max(measurements[key], prior[key])
            for key in ("minimum_free_disk_bytes", "minimum_available_ram_bytes"):
                measurements[key] = min(measurements[key], prior[key])
        budget["resources"] = measurements
        save_json(budget_path, budget)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    run(root, root / "data/v2/stage7/coordinate_expansion_v1", args.authorization,
        root / "artifacts/v2/stage7/coordinate_expansion_input_inventory.json", resume=args.resume)


if __name__ == "__main__":
    main()
