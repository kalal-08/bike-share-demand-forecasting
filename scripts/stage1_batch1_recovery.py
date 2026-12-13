"""One owner-approved February recovery; retained Parquet only, no source acquisition."""

import argparse
import base64
import json
import os
import time
from pathlib import Path

import psutil

from scripts.stage0_audit import LimitExceeded, digest
from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1 import (AUTH, ROOT, WORK, BatchGuard, BatchLedger, amend,
    append_event, cleanup_owned, close_month, finish_source, logical, parent_outcomes,
    take_batch_lock, timed_operation, verify_capsule)
from src.v2.data import fresh

RECEIPT = WORK/'february_recovery_authorization_v1.json'


class RecoveryLedger(BatchLedger):
    """Extend only February runtime; original source and failure debt stays authoritative."""

    def __init__(self, base, recovery):
        super().__init__(base.work, base.grant)
        self.recovery = recovery

    def charge(self, work, kind, count):
        raise ValueError('recovery requires zero new source rows, requests and payload')

    def reserve_time(self, work, phase, estimate):
        if Path(work).resolve() != self.month_path(self.recovery['month']):
            raise ValueError('recovery is restricted to the approved month')
        if time.time()+estimate >= self.recovery['deadline_epoch']:
            raise LimitExceeded('February recovery runtime exhausted')
        if (time.time()+estimate+self.grant['closeout_reserved_seconds'] >=
                self.grant['task_start_epoch']+self.grant['execution_seconds']):
            raise LimitExceeded('original batch closeout reserve exhausted')


def prepare():
    """Freeze a new authorization and code revision without backdating old evidence."""
    if RECEIPT.exists():
        raise ValueError('recovery authorization already exists; no clock reset')
    base = BatchLedger(WORK, json.loads(AUTH.read_text()))
    work = base.month_path('2025-02')
    old = json.loads((WORK/'executed-code-v2.json').read_text())
    records = {}
    for name, record in old['files'].items():
        path = ROOT/name
        if name != 'scripts/stage1_batch1.py' and digest(path, lambda: None) != record['sha256']:
            raise ValueError(f'original transformation lineage changed: {name}')
        records[name] = dict(sha256=digest(path, lambda: None), bytes=path.stat().st_size,
                             original_bytes_base64=base64.b64encode(path.read_bytes()).decode())
    name = 'scripts/stage1_batch1_recovery.py'
    records[name] = dict(sha256=digest(ROOT/name, lambda: None), bytes=(ROOT/name).stat().st_size,
                        original_bytes_base64=base64.b64encode((ROOT/name).read_bytes()).decode())
    capsule = WORK/'executed-code-v3.json'
    save_json(capsule, dict(files=records, previous=logical._pin(WORK/'executed-code-v2.json', lambda: None)))
    now = time.time()
    receipt = dict(status='OWNER_APPROVED_FEBRUARY_ONLY', month='2025-02',
        approved_request='rrpvoed, go with it whtever it best', issued_epoch=now,
        execution_seconds=14400, deadline_epoch=now+14400,
        original_authorization=base.authorization, original_totals=base.totals(),
        source_proof=logical._pin(work/'source_proof.json', lambda: None),
        budget_before=logical._pin(work/'budget.json', lambda: None),
        previous_stop=logical._pin(work/'resource_stop.json', lambda: None),
        zero_source_rows=True, zero_downloads=True, physical_limits='UNCHANGED',
        scope='Authenticate retained source; finish ordering, initial identity, verification, caches and cleanup. Preserve all prior charges.')
    save_json(RECEIPT, receipt)
    save_json(WORK/'execution_preflight-v3.json', dict(
        executed_code=logical._pin(capsule, lambda: None),
        recovery_authorization=logical._pin(RECEIPT, lambda: None)))
    print(json.dumps(receipt), flush=True)


def execute():
    preflight = verify_capsule(WORK, ROOT, 'execution_preflight-v3.json')
    if logical._pin(RECEIPT, lambda: None) != preflight['recovery_authorization']:
        raise ValueError('recovery authorization changed')
    receipt = json.loads(RECEIPT.read_text())
    base = BatchLedger(WORK, json.loads(AUTH.read_text()))
    if receipt['original_authorization'] != base.authorization or receipt['month'] != '2025-02':
        raise ValueError('recovery authority differs')
    ledger = RecoveryLedger(base, receipt)
    work = ledger.month_path('2025-02')
    ledger.reserve_time(work, 'launch', 3600)
    if psutil.virtual_memory().available < base.grant['min_available_start']:
        raise LimitExceeded('available launch RAM below reserve')
    lock = take_batch_lock(ledger)
    guard = None
    try:
        activation = work/'recovery_activation_v1.json'
        if not activation.exists():
            if logical._pin(work/'budget.json', lambda: None) != receipt['budget_before']:
                raise ValueError('pre-recovery budget differs')
            save_json(activation, dict(authorization=preflight['recovery_authorization'], epoch=time.time()))
            state = json.loads((work/'budget.json').read_text())
            amend(work, monthly_slice_seconds=receipt['deadline_epoch']-state['month_start_epoch'],
                  recovery_authorization=preflight['recovery_authorization'])
        stop = work/'resource_stop.json'
        archived = work/'resource_stop_before_recovery_v1.json'
        if stop.exists():
            if archived.exists() or logical._pin(stop, lambda: None) != receipt['previous_stop']:
                raise ValueError('unknown resource-stop evidence')
            stop.rename(archived)
        if digest(archived, lambda: None) != receipt['previous_stop']['sha256']:
            raise ValueError('original failure evidence differs')
        raw = ROOT/'data/raw/202502-citibike-tripdata.zip'
        guard = BatchGuard(ledger, work, [raw])
        # Closing the month must not disable the separately approved recovery deadline.
        guard.max_seconds = min(guard.max_seconds, receipt['deadline_epoch']-time.time())
        guard.start()
        save_json(WORK/f'launch-recovery-{time.time_ns()}.json', dict(pid=os.getpid(),
            created=psutil.Process().create_time(), authorization=preflight['recovery_authorization'],
            executed_code=preflight['executed_code']))
        before = ledger.totals()
        with timed_operation(work, 'recovery_source_authentication'):
            source_path = logical._authenticate(receipt['source_proof'], work.parent, guard.check)
            source = json.loads(source_path.read_text())
            state = json.loads((work/'budget.json').read_text())
            parent = state['parent']
            parents = logical._chain(parent, guard.check)
            if (not source['source_snapshot_complete'] or source['source_month'] != '2025-02'
                    or source['transformation_sha256'] != fresh.transformation_hash(guard.check)
                    or source['first_record_index'] != parents[0]['total_rows']+1
                    or source['budget_gate']['authorization_sha256'] != base.authorization['sha256']
                    or not all(m['eof'] and m['crc_status'] == 'PASS' for m in source['members'])
                    or digest(raw, guard.check) != source['archive_sha256']):
                raise ValueError('retained source provenance differs')
            for item in source['canonical_inputs']:
                logical._authenticate(item, work.parent, guard.check)
            counts = parent_outcomes(parent, guard.check)
        ref = finish_source(ledger, work, parent, receipt['source_proof'], guard, parents, counts)
        with timed_operation(work, 'registered_cleanup_and_closeout'):
            cleanup = cleanup_owned(ledger, work, ref, guard)
        close_month(work, logical._pin(work/'cleanup_result.json', guard.check), time.time())
        save_json(work/'month_handoff.json', dict(month='2025-02', accepted=ref, cleanup=cleanup,
                  totals=ledger.totals(), resources=guard.measurements()))
        shared_cleanup = cleanup_owned(ledger, WORK, ref, guard)
        if ledger.totals() != before:
            raise ValueError('verification-only recovery changed source accounting')
        completed = [json.loads((ledger.month_path(m)/'month_handoff.json').read_text()) for m in base.grant['months']]
        result = dict(status='FOUR_MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF', completed=completed,
            final_manifest=ref, cleanup=shared_cleanup, **ledger.totals(),
            elapsed_seconds=time.time()-base.grant['task_start_epoch'], recovery_resources=guard.measurements())
        save_json(WORK/'result.json', result)
        print(json.dumps(dict(status=result['status'], final_manifest=ref)), flush=True)
    except BaseException as exc:
        append_event(WORK/'failures.jsonl', dict(epoch=time.time(), type=type(exc).__name__, error=str(exc),
                                               totals=ledger.totals(), recovery=str(RECEIPT)))
        raise
    finally:
        if guard is not None:
            guard.stop()
        lock.rename(WORK/f'batch_writer_closed_{time.time_ns()}.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    prepare() if args.prepare else execute()
