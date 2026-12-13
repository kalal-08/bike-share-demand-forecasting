"""One approved cached May/June sequence, with immutable monthly and combined debt."""

import argparse
import json
import time
import threading
from dataclasses import replace
from pathlib import Path

from scripts.stage0_audit import LimitExceeded, digest
from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data.ingest import ingest, accounting_file


ROOT = Path(__file__).resolve().parents[3]


def disk_bytes(path):
    total = 0
    for item in path.rglob("*"):
        try:
            if item.is_file():
                total += item.stat().st_size
        except FileNotFoundError:
            continue
    return total


def check_retained_budget(total, baseline, max_total, max_new, margin=16*1024**2):
    if total >= max_total-margin:
        raise LimitExceeded("total retained Stage 1 disk ceiling")
    if total-baseline >= max_new-margin:
        raise LimitExceeded("combined additional disk ceiling")


class SampledResourceGuard(ResourceGuard):
    """Avoid per-MiB resampling; the independent 100-ms watchdog remains unchanged."""

    def check(self):
        now=time.monotonic()
        if now-self.started>=self.max_seconds:
            raise LimitExceeded('runtime ceiling')
        if threading.current_thread() is threading.main_thread() and now-getattr(self,'_last_sample',float('-inf'))<.1:
            return False
        super().check()
        self._last_sample=now
        return True


class BatchGuard(SampledResourceGuard):
    """Keep monthly disk limits and combined retained-storage limits simultaneously binding."""

    def __init__(self, path, combined, baseline, **kwargs):
        self.combined, self.baseline = combined, baseline
        self.peak_total = 0
        super().__init__(path, **kwargs)

    def check(self):
        if not super().check():
            return
        total = disk_bytes(self.path.parent)
        self.peak_total = max(self.peak_total, total)
        check_retained_budget(total, self.baseline, self.combined["max_total_retained_stage1_disk_bytes"],
                              self.combined["max_new_disk_bytes"])


def load_admitted_registry(config, authority):
    """A local ZIP member list is a pinned snapshot, never an independent provider claim."""
    if config.get("scope") != "CACHED_MAY_JUNE_ONLY_V1" or len(config["archives"]) != 2:
        raise ValueError("registry is not the approved cached May/June pair")
    specs = [ArchiveSpec.from_dict(dict(a, path=str(ROOT/a["path"]))) for a in config["archives"]]
    if [s.source_month for s in specs] != ["2026-05", "2026-06"]:
        raise ValueError("months differ from approved sequence")
    for spec, expected in zip(specs, authority["archives"]):
        if (spec.path.resolve() != (ROOT/expected["path"]).resolve() or spec.sha256 != expected["zip_sha256"]
                or {m.name for m in spec.members} != {m["name"] for m in expected["members"]}
                or len(spec.members) != len(expected["members"])):
            raise ValueError("registry differs from approved source pins")
        for member in spec.members:
            old = next(m for m in expected["members"] if m["name"] == member.name)
            if member.sha256 != old["sha256"] or member.size_bytes != old["size_bytes"]:
                raise ValueError("member pins differ from approved local audit")
    return specs


def execute(authority, specs, continuation=None):
    """Only the next passing month can enter the sequence; failure never launches a retry."""
    root = ROOT/"data/v2/stage1"
    report = ROOT/"artifacts/v2/ingest"
    state_path = root/("may_june_continuation.json" if continuation else "may_june_accounting.json")
    if state_path.exists():
        raise FileExistsError("combined attempt already exists; no automatic retry")
    prior = authority["prior_history"]
    old_path = root/"april_fresh_verify_1/accounting.json"
    old = json.loads(old_path.read_text())
    for name, value in authority["preserved_receipts"].items():
        if digest(ROOT/name, lambda: None) != value:
            raise ValueError("closed April accounting/evidence changed")
    if (old["status"] != "COMPLETE" or old["reserved_rows"] != prior["reserved_rows"]
            or old["elapsed_seconds"] != prior["elapsed_seconds"]
            or old["accepted_manifest_sha256"] != prior["april_manifest_sha256"]):
        raise ValueError("April acceptance/debt differs from approved checkpoint")
    combined = authority["proposed_combined_limits"]
    baseline = continuation["baseline_disk_bytes"] if continuation else disk_bytes(root)
    check_retained_budget(baseline, baseline, combined["max_total_retained_stage1_disk_bytes"], combined["max_new_disk_bytes"])
    state = {"status": "ACTIVE_NO_RETRY", "prior_history": prior, "baseline_disk_bytes": baseline,
             "new_reserved_rows": 0, "new_elapsed_seconds": 60,
             "preflight_audit_reserved_seconds": 60, "months": [], "automatic_retry": False,
             "limits": combined, "interrupted_runtime_upper_seconds": combined["max_new_runtime_seconds"]}
    state["live_debt_authority"] = "Active monthly accounting.json plus closed-month totals; no active monthly debt is refunded or replaced by a stale combined checkpoint."
    if continuation:
        state = dict(continuation,status="ACTIVE_NO_RETRY")
    save_json(state_path, state)
    parent = root/("may_initial" if continuation else "april_fresh_verify_1")
    active, guard = None, None
    try:
        pairs = list(zip(specs,authority["proposed_month_limits"]))
        for spec, budget in pairs[1:] if continuation else pairs:
            work = ROOT/budget["workspace"]
            work.mkdir(exist_ok=False)
            before_rows = state["new_reserved_rows"]
            before_clock = state["new_elapsed_seconds"]
            audit_charge = 60 if spec.source_month == "2026-05" else 0
            remaining = min(budget["max_new_runtime_seconds"]-audit_charge,
                            combined["max_new_runtime_seconds"]-before_clock)
            if remaining <= 0:
                raise LimitExceeded("combined processing clock exhausted")
            guard = BatchGuard(work, combined, baseline, max_seconds=remaining,
                max_rss=combined["max_aggregate_processing_rss_bytes"], max_disk=budget["max_new_disk_bytes"],
                min_free=combined["min_free_disk_bytes"], min_available_ram=combined["min_available_ram_runtime_bytes"])
            active = {"month": spec.source_month, "status": "ACTIVE_NO_RETRY", "workspace": budget["workspace"],
                      "prior_new_reserved_rows": before_rows, "prior_new_elapsed_seconds": before_clock,
                      "interrupted_month_runtime_upper_seconds": budget["max_new_runtime_seconds"]}
            state["months"].append(active)
            save_json(state_path, state)
            guard.started -= 2
            guard.start()
            limits = replace(Limits(), max_rows=budget["max_new_row_reservations"],
                             max_seconds=budget["max_new_runtime_seconds"],
                             max_disk=combined["max_total_retained_stage1_disk_bytes"])
            history = dict(reserved_rows=prior["reserved_rows"]+before_rows,
                           elapsed_seconds=prior["elapsed_seconds"]+before_clock,
                           row_ceiling=combined["cumulative_stage1_row_ceiling"],
                           accounting_sha256=digest(accounting_file(parent,guard.check), guard.check),
                           accounting_path=str(accounting_file(parent,guard.check)))
            print(f"Starting approved cached {spec.source_month}; no earlier source ZIP will be reparsed", flush=True)
            result = ingest([spec], work, limits, parent=parent, history=history)
            # All final source/parent authentication and cache checks belong to this same clock.
            for name, value in authority["preserved_receipts"].items():
                if digest(ROOT/name, guard.check) != value:
                    raise ValueError("closed April evidence changed during batch")
            guard.check()
            measured = guard.measurements()
            measured["peak_total_retained_stage1_disk_bytes"] = guard.peak_total
            active.update(status="PASS", new_source_rows=result["source_rows_parsed_this_operation"],
                          reserved_rows=result["reserved_rows"], runtime_seconds=measured["runtime_seconds"]+audit_charge,
                          resources=measured, manifest_sha256=result["accounting"]["accepted_manifest_sha256"])
            state.update(new_reserved_rows=before_rows+result["reserved_rows"],
                         new_elapsed_seconds=before_clock+measured["runtime_seconds"])
            state["cumulative_reserved_rows"] = prior["reserved_rows"]+state["new_reserved_rows"]
            state["cumulative_elapsed_seconds"] = prior["elapsed_seconds"]+state["new_elapsed_seconds"]
            save_json(state_path, state)
            save_json(report/f"{spec.source_month}_batch_result.json", dict(result, batch_controller=active))
            print(f"Accepted {spec.source_month}: fresh_rows={active['new_source_rows']:,}; zero-reparse cache PASS", flush=True)
            guard.stop()
            guard = None
            parent = work
        state["status"] = "COMPLETE_MAY_JUNE_INITIAL_BATCHES_PASS"
        save_json(state_path, state)
        save_json(report/"may_june_result.json", state)
        return state
    except BaseException as exc:
        state.update(status="FAILED_NO_RETRY", error=type(exc).__name__+": "+str(exc))
        if active is not None:
            active["status"] = "FAILED_NO_RETRY"
            receipt = ROOT/active["workspace"]/"accounting.json"
            if receipt.exists():
                debt = json.loads(receipt.read_text())
                state["new_reserved_rows"] = active["prior_new_reserved_rows"]+debt.get("reserved_rows", 0)
            if guard:
                measured=guard.measurements()
                measured["peak_total_retained_stage1_disk_bytes"]=guard.peak_total
                active["resources"]=measured
                state["new_elapsed_seconds"] = active["prior_new_elapsed_seconds"]+measured["runtime_seconds"]
        state["cumulative_reserved_rows"] = prior["reserved_rows"]+state["new_reserved_rows"]
        save_json(state_path, state)
        save_json(report/("may_june_continuation_failure.json" if continuation else "may_june_failure.json"), state)
        raise
    finally:
        if guard:
            guard.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-approved-may-june", action="store_true", required=True)
    parser.parse_args()
    authority = json.loads((ROOT/"artifacts/v2/ingest/may_june_authorization.json").read_text())
    if not authority.get("owner_approved") or authority.get("scope") != "CACHED_MAY_JUNE_ONLY_V1":
        raise ValueError("no approved combined May/June grant")
    caps = authority["proposed_combined_limits"]
    months = authority["proposed_month_limits"]
    if (caps["max_new_row_reservations"] != 12000000 or caps["cumulative_stage1_row_ceiling"] != 19728000
            or caps["max_new_runtime_seconds"] != 7200 or caps["max_new_disk_bytes"] != 14*1024**3
            or caps["max_total_retained_stage1_disk_bytes"] != 18*1024**3
            or caps["max_aggregate_processing_rss_bytes"] != 2*1024**3
            or caps["min_free_disk_bytes"] != 10*1024**3
            or [m["max_new_row_reservations"] for m in months] != [5500000,6500000]
            or [m["max_new_runtime_seconds"] for m in months] != [3600,3600]
            or [m["max_new_disk_bytes"] for m in months] != [6*1024**3,8*1024**3]):
        raise ValueError("combined/per-month limits differ from approved numeric caps")
    for name, value in authority["execution_code_hashes"].items():
        if digest(ROOT/name, lambda: None) != value:
            raise ValueError("execution code/config differs from approved pins")
    config = json.loads((ROOT/"configs/v2/cached_may_june.json").read_text())
    execute(authority, load_admitted_registry(config, authority))


if __name__ == "__main__":
    main()
