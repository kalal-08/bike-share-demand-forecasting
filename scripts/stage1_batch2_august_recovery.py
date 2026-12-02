"""One approved August replacement identity; retained source objects, no CSV path."""

import base64
import hashlib
import json
import os
import time
from pathlib import Path

import psutil

from scripts.stage0_audit import LimitExceeded, digest
from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1 import (ROOT, BatchGuard, BatchLedger, activate_recovery_namespace,
    amend, append_event, cleanup_owned, close_month, execute, finish_source, logical,
    parent_outcomes, take_batch_lock, timed_operation, verify_capsule)
from scripts.stage1_october import finish_acceptance
from scripts.stage1_october_cleanup import verify_source_cache
from src.v2.data import fresh

WORK = ROOT/'data/v2/stage1/batch2_202503_202510'
AUTH = ROOT/'artifacts/v2/ingest/batch2_authorization_v1.json'
MONTH = '2025-08'


def freeze(ledger, inputs, guard, *, revision='v4', previous_revision='v3', test_names=None):
    """Retain the original capsule and pin this tested, permitted execution revision."""
    recovery, receipt, _ = ledger.month_recoveries[MONTH]
    previous = logical._pin(WORK/f'executed-code-{previous_revision}.json', guard.check)
    if previous_revision == 'v3' and previous['sha256'] != recovery['previous_executed_code_sha256']:
        raise ValueError('original executed-code lineage differs')
    old = json.loads(Path(previous['path']).read_text())
    allowed = set(ledger.grant['owned_companions']) | set(recovery['additional_owned_companions'])
    for amendment, _ in ledger.request_extensions.values():
        allowed.update(amendment.get('additional_owned_companions', []))
    for name, record in old['files'].items():
        content = base64.b64decode(record['original_bytes_base64'], validate=True)
        if len(content) != record['bytes'] or hashlib.sha256(content).hexdigest() != record['sha256']:
            raise ValueError('original embedded execution bytes differ')
        if name not in allowed and digest(ROOT/name, guard.check) != record['sha256']:
            raise ValueError('unapproved execution revision: '+name)
    files = {}
    for name in sorted(set(old['files']) | set(recovery['additional_owned_companions'])):
        content = (ROOT/name).read_bytes()
        files[name] = dict(bytes=len(content), sha256=hashlib.sha256(content).hexdigest(),
                           original_bytes_base64=base64.b64encode(content).decode())
    tests = []
    for name in (test_names or ('august-recovery-green-v1', 'august-activation-green-v1', 'august-full-v4')):
        path = WORK/(name+'.json')
        result = json.loads(path.read_text())
        if result['returncode'] != 0 or 'passed' not in result['stdout']:
            raise ValueError('recovery validation not passing: '+name)
        tests.append(logical._pin(path, guard.check))
    capsule, preflight = WORK/f'executed-code-{revision}.json', WORK/f'execution_preflight-{revision}.json'
    if capsule.exists() or preflight.exists():
        raise ValueError('existing execution evidence requires checkpoint review, not overwrite')
    save_json(capsule, dict(files=files, previous=previous,
        change_scope='Owner-approved scoped revision; immutable source artifacts, scientific contracts and historical charges preserved'))
    save_json(preflight, dict(epoch=time.time(), executed_code=logical._pin(capsule, guard.check),
        authorization=ledger.authorization, recovery_authorization=receipt, tests=tests,
        authenticated_inputs=inputs, totals=ledger.totals(), resources=guard.measurements()))
    return verify_capsule(WORK, ROOT, preflight.name)


def recover():
    ledger = BatchLedger(WORK, json.loads(AUTH.read_text()))
    recovery, receipt, active = ledger.month_recoveries[MONTH]
    if active:
        raise ValueError('recovery already activated; authenticate its checkpoints before another launch')
    if time.time()+600 >= recovery['deadline_epoch']:
        raise LimitExceeded('recovery preparation/runtime exhausted')
    if psutil.virtual_memory().available < ledger.grant['min_available_start']:
        raise LimitExceeded('available launch RAM below reserve')
    if (WORK.parent/'source_once_writer.lock').exists():
        raise ValueError('unknown source-once writer lock blocks replacement')
    lock = take_batch_lock(ledger)
    old = Path(recovery['original_work'])
    raw = ROOT/'data/raw/202508-citibike-tripdata.zip'
    guard = BatchGuard(ledger, WORK, [raw])
    guard.max_seconds = min(guard.max_seconds, recovery['deadline_epoch']-time.time())
    guard.start()
    new = None
    try:
        before = ledger.totals()
        with timed_operation(WORK, 'august_recovery_input_authentication'):
            logical._authenticate(recovery['original_budget'], WORK.parent, guard.check)
            state = json.loads((old/'budget.json').read_text())
            if state['status'] != 'BLOCKED' or not state['initial_identity_build_reserved']:
                raise ValueError('failed initial build no longer matches approved boundary')
            source = json.loads((old/'source_proof.json').read_text())
            inherited = json.loads((old/'accounting.json').read_text())
            logical._authenticate(inherited['source_proof'], WORK.parent, guard.check)
            parent = state['parent']
            parents = logical._chain(parent, guard.check)
            if (source['source_month'] != MONTH or not source['source_snapshot_complete']
                    or source['transformation_sha256'] != fresh.transformation_hash(guard.check)
                    or source['first_record_index'] != parents[0]['total_rows']+1
                    or sum(m['parsed_rows'] for m in source['members']) != state['source_csv_rows_parsed']
                    or not all(m['eof'] and m['crc_status']=='PASS' for m in source['members'])
                    or inherited['parent'] != parent or source['budget_gate']['authorization_sha256'] != ledger.authorization['sha256']):
                raise ValueError('retained source lineage or completeness differs')
            ordered = json.loads(Path(inherited['source_proof']['path']).read_text())
            if logical._pin(old/'source_proof.json', guard.check) != ordered['original_source_proof']:
                raise ValueError('original source proof no longer matches ordered proof')
            reader_path = logical._authenticate(ordered['logical_reader'], WORK.parent, guard.check)
            reader = json.loads(reader_path.read_text())
            if reader['inputs'] != source['canonical_inputs'] or reader['first'] != source['first_record_index']:
                raise ValueError('validated logical-reader range differs')
            for item in source['canonical_inputs']:
                logical._authenticate(item, WORK.parent, guard.check)
            if digest(raw, guard.check) != source['archive_sha256']:
                raise ValueError('retained original ZIP identity differs')
            inputs = {name:logical._pin(old/name, guard.check) for name in
                ('source_proof.json','ordered_source_proof.json','archive_spec.json','official-metadata.json')}
            inputs['failed_identity'] = logical._pin(old/'identity.sqlite', guard.check)
            inputs['july_parent'] = parent
            inputs['logical_reader'] = ordered['logical_reader']
        preflight = freeze(ledger, inputs, guard)
        new = activate_recovery_namespace(ledger, MONTH, inputs)
        guard.stop()
        ledger = BatchLedger(WORK, json.loads(AUTH.read_text()))
        if ledger.totals() != before:
            raise ValueError('namespace activation changed inherited charges')
        guard = BatchGuard(ledger, new, [raw])
        guard.start()
        save_json(WORK/f'launch-august-recovery-{time.time_ns()}.json', dict(pid=os.getpid(),
            created=psutil.Process().create_time(), executed_code=preflight['executed_code'],
            authorization=ledger.authorization, recovery_authorization=receipt))
        proof = logical._pin(new/'source_proof.json', guard.check)
        counts = parent_outcomes(parent, guard.check)
        ref = finish_source(ledger, new, parent, proof, guard, parents, counts)
        guard.begin_phase('monthly_registered_cleanup_and_closeout', 900,
            'No new deletion authority; exact cache and reader verification', 1,
            'Authenticated closeout receipt')
        with timed_operation(new, 'registered_cleanup_and_closeout'):
            cleanup = cleanup_owned(ledger, new, ref, guard)
        close_month(new, logical._pin(new/'cleanup_result.json', guard.check), time.time())
        save_json(new/'month_handoff.json', dict(month=MONTH, accepted=ref, cleanup=cleanup,
            totals=ledger.totals(), resources=guard.measurements(), recovery_authorization=receipt))
        if ledger.totals() != before:
            raise ValueError('replacement verification changed source accounting')
        for item in inputs.values():
            logical._authenticate(item, WORK.parent, guard.check)
        logical._authenticate(recovery['original_budget'], WORK.parent, guard.check)
        save_json(WORK/'august_recovery_result_v1.json', dict(status='PASS_SOURCE_SNAPSHOT_ONLY',
            accepted=ref, recovery_authorization=receipt, original_failed_budget=recovery['original_budget'],
            zero_new_source_rows=True, zero_downloads=True, original_artifacts='AUTHENTICATED_UNCHANGED',
            charged_recovery_seconds=time.time()-recovery['execution_start_epoch'], totals=ledger.totals(),
            resources=guard.measurements()))
        print(json.dumps(dict(status='AUGUST_RECOVERY_ACCEPTED', accepted=ref)), flush=True)
    except BaseException as exc:
        append_event(WORK/'failures.jsonl', dict(epoch=time.time(), type=type(exc).__name__,
            error=str(exc), recovery=receipt, totals=ledger.totals()))
        if new and (new/'budget.json').exists():
            state = json.loads((new/'budget.json').read_text())
            amend(new, status='BLOCKED', failures=state['failures']+[dict(epoch=time.time(),error=str(exc))])
        raise
    finally:
        guard.stop()
        lock.rename(WORK/f'batch_writer_closed_{time.time_ns()}.json')


def validate_finalization_checkpoint(work, check):
    """No time-only grant can turn a missing identity checkpoint into a rebuild."""
    work = Path(work)
    descriptor, accounting = work/'identity_descriptor.json', work/'accounting.json'
    if not descriptor.exists() or not accounting.exists():
        raise ValueError('finalization requires a complete identity checkpoint')
    state = json.loads(accounting.read_text())
    if digest(descriptor, check) != state.get('identity_descriptor_sha256'):
        raise ValueError('finalization requires an authenticated complete identity')
    manifest = json.loads(descriptor.read_text())
    logical._authenticate(manifest['identity'], work.parent, check)
    for partitions in state.get('identity_partition_checkpoints', {}).values():
        for pin in partitions.values():
            logical._authenticate(pin, work.parent, check)
    return manifest


def resume_outer_candidate(work, extension):
    """Reopen only the authorized producer state; public readers remain strict."""
    state = json.loads((Path(work)/'budget.json').read_text())
    if state.get('finalization_authorization') != extension:
        raise ValueError('candidate recovery authority differs')
    if (Path(work)/'resource_stop.json').exists():
        raise ValueError('physical resource stop requires separate review')
    amend(work, status='PENDING')


def finalize(*, cached=False):
    ledger = BatchLedger(WORK, json.loads(AUTH.read_text()))
    if not ledger.finalization_extension:
        raise ValueError('time-only finalization authority missing')
    work = ledger.month_path(MONTH)
    extension = logical._pin(WORK/'august_finalization_authorization_v1.json', lambda: None)
    if not cached and digest(work/'budget.json', lambda: None) != ledger.finalization_extension['stopped_budget_sha256']:
        raise ValueError('stopped finalization accounting differs; review checkpoint before relaunch')
    if psutil.virtual_memory().available < ledger.grant['min_available_start']:
        raise LimitExceeded('available launch RAM below reserve')
    if (WORK.parent/'source_once_writer.lock').exists():
        raise ValueError('unknown source-once writer lock blocks finalization')
    lock = take_batch_lock(ledger)
    before = ledger.totals()
    save_json(WORK/('august_finalization_stopped_budget_v2.json' if cached else 'august_finalization_stopped_budget_v1.json'),
              json.loads((work/'budget.json').read_text()))
    state = json.loads((work/'budget.json').read_text())
    amend(work, monthly_slice_seconds=ledger.recovery_deadline(work)-state['month_start_epoch'],
          finalization_authorization=extension)
    guard = BatchGuard(ledger, work, [ROOT/'data/raw/202508-citibike-tripdata.zip'])
    guard.start()
    try:
        with timed_operation(work, 'finalization_checkpoint_authentication'):
            manifest = validate_finalization_checkpoint(work, guard.check)
            inputs = json.loads((work/'recovery_inputs.json').read_text())['authenticated_inputs']
            if not cached:
                for pin in inputs.values():
                    logical._authenticate(pin, WORK.parent, guard.check)
            proof = logical._pin(work/'source_proof.json', guard.check)
            parents = logical._chain(manifest['parent'], guard.check) if not cached else None
        preflight = freeze(ledger, inputs, guard, revision='v6' if cached else 'v5',
            previous_revision='v5' if cached else 'v4',
            test_names=('august-finalization-green-v1','august-finalization-entry-green-v1',
                        'august-finalization-full-v5','august-finalization-estimate-green-v1')
                        + (('august-candidate-state-green-v1',) if cached else ()))
        save_json(WORK/f'launch-august-finalization-{time.time_ns()}.json', dict(
            pid=os.getpid(), created=psutil.Process().create_time(),
            executed_code=preflight['executed_code'], finalization_authorization=extension))
        resume_outer_candidate(work, extension)
        if cached:
            ref = logical._pin(work/'accepted/manifest.json', guard.check)
            accounting = json.loads((work/'accounting.json').read_text())
            result = json.loads((work/'reconciliation.json').read_text())
            if (accounting['status'] != 'COMPLETE' or accounting['accepted_manifest_sha256'] != ref['sha256']
                    or result['status'] != 'PASS' or result['manifest'] != ref
                    or result['verifier_sha256'] != digest(Path(fresh.__file__), guard.check)):
                raise ValueError('completed candidate/reconciliation lineage differs')
            with timed_operation(work, 'candidate_cache_zero_source_reparse_recovery'):
                ordered = logical._pin(work/'ordered_source_proof.json', guard.check)
                if logical.publish_collection(work, ordered, guard, parent=manifest['parent'],
                        identity_bytes=ledger.grant['identity_bytes']) != ref:
                    raise ValueError('candidate cache differs')
                verify_source_cache(work, guard)
            amend(work, status='COMPLETE', accepted_manifest_sha256=ref['sha256'], cache_reuse_verified=True,
                  reconciliation=logical._pin(work/'reconciliation.json', guard.check))
            finish_acceptance(work, ref, guard)
        else:
            counts = parent_outcomes(manifest['parent'], guard.check)
            ref = finish_source(ledger, work, manifest['parent'], proof, guard, parents, counts)
        guard.begin_phase('monthly_registered_cleanup_and_closeout', 900,
            'No new deletion authority; authenticated retained-output closeout', 1, 'Pinned handoff')
        with timed_operation(work, 'registered_cleanup_and_closeout'):
            cleanup = cleanup_owned(ledger, work, ref, guard)
        close_month(work, logical._pin(work/'cleanup_result.json', guard.check), time.time())
        if ledger.totals() != before:
            raise ValueError('time-only finalization changed source accounting')
        save_json(work/'month_handoff.json', dict(month=MONTH, accepted=ref, cleanup=cleanup,
            totals=ledger.totals(), resources=guard.measurements(), finalization_authorization=extension))
        save_json(WORK/'august_finalization_result_v1.json', dict(status='PASS_SOURCE_SNAPSHOT_ONLY',
            accepted=ref, totals=ledger.totals(), resources=guard.measurements(),
            finalization_authorization=extension, zero_new_source_rows=True, zero_downloads=True,
            replacement_identity_builds=0))
        print(json.dumps(dict(status='AUGUST_FINALIZATION_ACCEPTED', accepted=ref)), flush=True)
    except BaseException as exc:
        append_event(WORK/'failures.jsonl', dict(epoch=time.time(), error=str(exc),
            finalization_authorization=extension, totals=ledger.totals(), resources=guard.measurements()))
        state = json.loads((work/'budget.json').read_text())
        amend(work, status='BLOCKED', resources=guard.measurements(),
              failures=state['failures']+[dict(epoch=time.time(), error=str(exc))])
        raise
    finally:
        guard.stop()
        lock.rename(WORK/f'batch_writer_closed_{time.time_ns()}.json')


def closeout():
    """Reuse authenticated completed proofs; execute only the unstarted closeout."""
    ledger = BatchLedger(WORK, json.loads(AUTH.read_text()))
    authority = ledger.closeout_extension
    if authority is None:
        raise ValueError('closeout-only authority missing')
    work = ledger.month_path(MONTH)
    if digest(work/'budget.json', lambda: None) != authority['stopped_budget_sha256']:
        raise ValueError('closeout stopped-budget identity differs')
    if psutil.virtual_memory().available < ledger.grant['min_available_start']:
        raise LimitExceeded('available launch RAM below reserve')
    if (WORK.parent/'source_once_writer.lock').exists() or (work/'resource_stop.json').exists():
        raise ValueError('writer or physical resource stop blocks closeout')
    lock = take_batch_lock(ledger)
    state = json.loads((work/'budget.json').read_text())
    save_json(WORK/'august_closeout_stopped_budget_v1.json', state)
    extension = logical._pin(WORK/'august_closeout_authorization_v1.json', lambda: None)
    before = ledger.totals()
    amend(work, monthly_slice_seconds=ledger.recovery_deadline(work)-state['month_start_epoch'],
          closeout_authorization=extension)
    guard = BatchGuard(ledger, work, [ROOT/'data/raw/202508-citibike-tripdata.zip'])
    guard.start()
    try:
        guard.begin_phase('monthly_registered_cleanup_and_closeout', 900,
            'Only outstanding no-deletion cache/reader closeout', 1, 'Authenticated month handoff')
        stop = json.loads((WORK/'august_finalization_stop_v1.json').read_text())
        inputs = {'stop_receipt': logical._pin(WORK/'august_finalization_stop_v1.json', guard.check)}
        for name, key in (('accounting.json','accounting'), ('verification.json','verification_proof'),
                          ('reconciliation.json','reconciliation_proof'), ('result.json','result')):
            pin = dict(stop[key], path=str(work/name))
            logical._authenticate(pin, WORK.parent, guard.check)
            inputs[name] = pin
        ref = logical._pin(work/'accepted/manifest.json', guard.check)
        accounting = json.loads((work/'accounting.json').read_text())
        verification = json.loads((work/'verification.json').read_text())
        result = json.loads((work/'reconciliation.json').read_text())
        if (not all(state.get(k) for k in ('finalized','public_cache_verified','cache_reuse_verified'))
                or state['accepted_manifest_sha256'] != ref['sha256']
                or accounting['status'] != 'COMPLETE' or accounting['accepted_manifest_sha256'] != ref['sha256']
                or verification['result']['status'] != 'PASS'
                or verification['scope']['output_descriptor_sha256'] != ref['sha256']
                or verification['scope']['verifier_sha256'] != digest(Path(logical.__file__), guard.check)
                or result['status'] != 'PASS' or result['manifest'] != ref
                or result['verifier_sha256'] != digest(Path(fresh.__file__), guard.check)):
            raise ValueError('closeout completed-proof lineage differs')
        preflight = freeze(ledger, inputs, guard, revision='v7', previous_revision='v6',
                           test_names=('august-closeout-green-v1',))
        save_json(WORK/f'launch-august-closeout-{time.time_ns()}.json', dict(pid=os.getpid(),
            created=psutil.Process().create_time(), executed_code=preflight['executed_code'], closeout_authorization=extension))
        amend(work, status='COMPLETE')
        with timed_operation(work, 'registered_cleanup_and_closeout'):
            cleanup = cleanup_owned(ledger, work, ref, guard)
        close_month(work, logical._pin(work/'cleanup_result.json', guard.check), time.time())
        if ledger.totals() != before:
            raise ValueError('closeout changed source accounting')
        save_json(work/'month_handoff.json', dict(month=MONTH, accepted=ref, cleanup=cleanup,
            totals=ledger.totals(), resources=guard.measurements(), closeout_authorization=extension))
        save_json(WORK/'august_closeout_result_v1.json', dict(status='PASS_SOURCE_SNAPSHOT_ONLY',
            accepted=ref, totals=ledger.totals(), resources=guard.measurements(),
            closeout_authorization=extension, new_source_rows=0, downloads=0, identity_builds=0))
        print(json.dumps(dict(status='AUGUST_CLOSED', accepted=ref)), flush=True)
    except BaseException as exc:
        append_event(WORK/'failures.jsonl', dict(epoch=time.time(), error=str(exc),
            closeout_authorization=extension, totals=ledger.totals(), resources=guard.measurements()))
        state = json.loads((work/'budget.json').read_text())
        amend(work, status='BLOCKED', resources=guard.measurements(),
              failures=state['failures']+[dict(epoch=time.time(), error=str(exc))])
        raise
    finally:
        guard.stop()
        lock.rename(WORK/f'batch_writer_closed_{time.time_ns()}.json')


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--finalize']:
        finalize()
    elif sys.argv[1:] == ['--finish-candidate']:
        finalize(cached=True)
    elif sys.argv[1:] == ['--closeout']:
        closeout()
    else:
        recover()
        execute(preflight_name='execution_preflight-v4.json', authorization=AUTH)
