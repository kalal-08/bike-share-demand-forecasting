"""Cached-only Stage 5 sensitivity execution; source and identity readers are not called."""

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import time

import psutil

from scripts.stage0_snapshot import save_json
from scripts.stage5_pilot import PilotMeter, GIB
from src.v2.operations.extraction import read_cache
from src.v2.operations.sensitivity import run_cases, read_scenarios

LIMITS=dict(source_rows=0,source_bytes=0,identity_keys=0,identity_probes=0,identity_selects=0,
    cache_rows=1000000,cache_bytes=512*1024**2,authentication_bytes=2*GIB,
    derived_rows=4000000,outcome_rows=1200000)


def main():
    repo=Path(__file__).resolve().parents[1];work=repo/'data/v2/stage5/batch3_cached_v1'
    if (work/'authorization.json').exists():raise ValueError('existing grant must be recovered explicitly')
    if psutil.virtual_memory().available<GIB:raise RuntimeError('prelaunch RAM reserve')
    prior=repo/'data/v2/stage5/batch2_february_v1';accepted=json.loads((prior/'accepted_manifest.json').read_text(encoding='utf-8'))
    if accepted['status']!='BATCH2_PASS_RESEARCH_SCOPE':raise ValueError('Batch 2 not accepted')
    owner=json.loads((repo/'artifacts/v2/stage5/owner_trace_acceptance.json').read_text(encoding='utf-8'))
    if owner['status']!='OWNER_ACCEPTED_BOTH_TRACES':raise ValueError('owner acceptance unavailable')
    auth=dict(status='OWNER_APPROVED_BATCH3_CACHED_SLICE',activated_epoch=time.time(),max_seconds=900,limits=LIMITS,
        physical=dict(cumulative_stage5_disk=4*GIB,aggregate_rss=2*GIB,free_disk_reserve=10*GIB,
            prelaunch_ram=GIB,during_ram=512*1024**2,native_memory=512*1024**2,spill=GIB),
        prior_budget_sha256=hashlib.sha256((prior/'budget.json').read_bytes()).hexdigest(),
        batch2_acceptance_sha256=hashlib.sha256((prior/'accepted_manifest.json').read_bytes()).hexdigest(),
        owner_acceptance_sha256=hashlib.sha256((repo/'artifacts/v2/stage5/owner_trace_acceptance.json').read_bytes()).hexdigest(),
        scope='TWELVE_FIXED_CASES_ELEVEN_NEW_REPLAYS_NO_SOURCE_OR_IDENTITY_READS')
    save_json(work/'authorization.json',auth)
    save_json(work/'budget.json',dict(authorization_sha256=hashlib.sha256((work/'authorization.json').read_bytes()).hexdigest(),
        reservations={},phases={},status='ACTIVE'))
    meter=PilotMeter(work);save_json(work/'worker.json',dict(pid=os.getpid(),created=psutil.Process().create_time(),status='RUNNING'))
    try:
        meter.guard.start()
        with meter.phase('accepted_event_cache'):
            cache_ref=accepted['event_cache'];manifest=json.loads(meter.authenticate(cache_ref,prior).read_text(encoding='utf-8'))
            meter.reserve('cache_bytes',sum(p['bytes'] for p in manifest['outputs'].values()));meter.reserve('cache_rows',1045)
            meter.reserve('derived_rows',2*1045)
            loaded=read_cache(cache_ref,prior,meter)
            if len(loaded['trips'])!=1045 or len(loaded['admission'].events)!=1055:raise ValueError('accepted cache population differs')
        with meter.phase('eleven_cached_sensitivities'):
            collection=run_cases(work,loaded,accepted['replay_manifest'],meter)
        with meter.phase('normal_reader_and_acceptance'):
            meter.reserve('derived_rows',12*1055);meter.reserve('outcome_rows',12*1055)
            outputs=read_scenarios(collection,work.parent,meter)
            if len(outputs)!=12:raise ValueError('case coverage differs')
            meter.assert_unchanged()
            save_json(work/'accepted_manifest.json',dict(status='BATCH3_CACHED_PASS_RESEARCH_SCOPE',collection=collection,
                cases=12,new_replays=11,pilot_reused=1,offered_events_per_case=1055,source_rows=0,identity_queries=0,
                normal_reader_cache='PASS',conservation_violations=0,capacity_violations=0,full_stage5_pass=False))
        old=deepcopy(meter.budget);meter.budget.update(status='ACCEPTED',elapsed_seconds=time.time()-auth['activated_epoch'],resources=meter.guard.measurements());meter.persist(old)
        save_json(work/'worker_completion.json',dict(pid=os.getpid(),status='COMPLETE'))
        print(json.dumps(dict(status='BATCH3_CACHED_PASS',collection=collection,seconds=meter.budget['elapsed_seconds'])))
    except BaseException as exc:
        old=deepcopy(meter.budget);meter.budget.update(status='BLOCKED',error=str(exc),elapsed_seconds=time.time()-auth['activated_epoch'],resources=meter.guard.measurements());meter.persist(old)
        raise
    finally:meter.guard.stop()


if __name__=='__main__':main()
