"""Verify retained May without CSV decoding; continue with June only after acceptance."""

import argparse
import hashlib
import importlib.util
import json
import zipfile
import copy
import os
import time
from dataclasses import asdict
from pathlib import Path

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from src.v2.data import ingest as pipeline
from src.v2.data.archive import audit_archive
from src.v2.data.cached_batches import ROOT, BatchGuard, execute, load_admitted_registry
from src.v2.data.recovery import verify_candidate_cache
from src.v2.data.source_verify import reconcile, compare_stream
from src.v2.contracts.archive import Limits


def authenticate_may_recipe(spec,parent,failed,authority,grant,guard):
    """Authenticate the original source transformation before spending any CSV allowance."""
    original=Path(grant['executed_ingest_path'])
    if digest(original,guard)!=authority['execution_code_hashes']['src/v2/data/ingest.py']:
        raise ValueError('executed May transformation backup is not authenticated')
    for name in ('src/v2/data/canonical.py','src/v2/data/zipstream.py','src/v2/data/archive.py',
                 'src/v2/contracts/trip.py','scripts/stage0_followup.py','scripts/stage0_audit.py'):
        if digest(ROOT/name,guard)!=authority['execution_code_hashes'][name]:
            raise ValueError('source transformation changed after the failed attempt')
    definition=importlib.util.spec_from_file_location('executed_may_recipe',original)
    module=importlib.util.module_from_spec(definition)
    definition.loader.exec_module(module)
    hashes={name:authority['execution_code_hashes'][name] for name in pipeline.code_hashes()}
    module.code_hashes=lambda:hashes
    parent_pin=digest(parent/'accepted/manifest.json',guard)
    expected=hashlib.sha256(json.dumps([module.snapshot_key([spec]),parent_pin]).encode()).hexdigest()
    if expected!=failed['data_snapshot_hash']:
        raise ValueError('retained May snapshot differs from the executed recipe')
    return hashes,parent_pin


def comparison_elapsed(work,grant):
    """Never discard newer acceptance/failure charges when resuming source-proof verification."""
    import psutil
    area=Path(work)/'comparison'
    paths=[area/'accounting.json',Path(work)/'acceptance_accounting.json',
           *area.glob('failure-closure-*.json'),*area.glob('failure-metrics-*.json')]
    records=[json.loads(p.read_text()) for p in paths if p.exists()]
    elapsed=max([grant['prior_may_charged_seconds']]+[r.get('elapsed_seconds',0) for r in records])
    elapsed=max([elapsed]+[r.get('elapsed_at_run_start',grant['prior_may_charged_seconds'])+r['resources']['runtime_seconds']
                           for r in records if 'resources' in r])
    state=json.loads((area/'accounting.json').read_text()) if (area/'accounting.json').exists() else {}
    started=state.get('run_started_monotonic')
    closed=any(r.get('closed_run_started_monotonic')==started for r in records) if started else True
    if started and state.get('status')!='COMPLETE' and not closed:
        # Charge interrupted downtime conservatively; a reboot consumes the uncertain remaining clock.
        elapsed=max(elapsed,state['elapsed_at_run_start']+time.monotonic()-started
                    if state.get('run_boot_time')==psutil.boot_time() else grant['may_total_seconds'])
    return elapsed


def fresh_compare_may(spec,parent,work,authority,grant,guard,*,resume=False):
    """Serialize one comparison or checkpoint-only continuation in its own namespace."""
    area=Path(work)/'comparison'
    area.mkdir(exist_ok=resume)
    lock_path=area/'writer.lock'
    if resume and lock_path.exists():
        import psutil
        owner=json.loads(lock_path.read_text())
        try:
            alive=psutil.Process(owner['pid']).create_time()==owner['created']
        except psutil.NoSuchProcess:
            alive=False
        if alive:
            raise RuntimeError('comparison writer is still active')
        lock_path.rename(area/f'stale-writer-{len(list(area.glob("stale-writer-*.json")))+1:03d}.json')
    lock=lock_path.open('x')
    import psutil
    json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time()),lock)
    lock.flush()
    os.fsync(lock.fileno())
    base=comparison_elapsed(work,grant) if resume else grant['prior_may_charged_seconds']
    try:
        if base>=grant['may_total_seconds'] or base-grant['prior_may_charged_seconds']>=grant['comparison_seconds']:
            raise RuntimeError('May comparison clock exhausted')
        return _fresh_compare_may(spec,parent,work,authority,grant,guard,resume=resume)
    except BaseException as exc:
        path=area/'accounting.json'
        state=json.loads(path.read_text()) if path.exists() else {}
        elapsed=max(state.get('elapsed_seconds',base),base+guard.measurements()['runtime_seconds'])
        closure=dict(state,status='FAILED_CHARGED_NO_CSV_RETRY',error=type(exc).__name__+': '+str(exc),
            elapsed_seconds=elapsed,closed_run_started_monotonic=state.get('run_started_monotonic'))
        save_json(area/f'failure-closure-{len(list(area.glob("failure-closure-*.json")))+1:03d}.json',closure)
        if path.exists() and not path.with_suffix('.json.pending').exists():
            save_json(path,dict(state,elapsed_seconds=elapsed,status='FAILED_CHARGED_NO_CSV_RETRY'))
        raise
    finally:
        lock.close()
        lock_path.unlink()


def _fresh_compare_may(spec,parent,work,authority,grant,guard,*,resume=False):
    """Earn a new source anchor once; later verification may reuse it without CSV decoding."""
    work=Path(work)
    area=work/'comparison'
    path=area/'accounting.json'
    proof_path=area/'source_proof.json'
    original_hash=digest(work/'accounting.json',guard.check)
    old=json.loads((work/'accounting.json').read_text())
    base=grant['prior_may_charged_seconds']
    start_elapsed=base
    if resume:
        state=json.loads(path.read_text())
        start_elapsed=comparison_elapsed(work,grant)
    else:
        state=dict(status='ACTIVE_FRESH_SOURCE_COMPARISON',original_failed_accounting_sha256=original_hash,
            prior_reserved_rows=old['reserved_rows'],prior_stage1_reserved_rows=grant['prior_stage1_reserved_rows'],
            additional_reserved_rows=0,reserved_rows=old['reserved_rows'],
            cumulative_reserved_rows=grant['prior_stage1_reserved_rows'],
            comparison_row_cap=grant['comparison_row_cap'],elapsed_seconds=base,source_csv_rows_parsed=0,
            may_row_ceiling=grant['may_row_ceiling'],may_total_seconds=grant['may_total_seconds'],
            comparison_seconds=grant['comparison_seconds'],data_snapshot_hash=old['data_snapshot_hash'])
        save_json(path,state)
    import psutil
    state.update(run_started_monotonic=guard.started,run_boot_time=psutil.boot_time(),
        elapsed_at_run_start=start_elapsed,elapsed_seconds=start_elapsed,status='ACTIVE_CHECKPOINT_AUTHENTICATION' if resume else state['status'])
    save_json(path,state)
    durable=copy.deepcopy(state)

    def checkpoint(**changes):
        candidate=dict(state,**changes,elapsed_seconds=start_elapsed+guard.measurements()['runtime_seconds'])
        exhausted=candidate['elapsed_seconds']>grant['may_total_seconds'] or candidate['elapsed_seconds']-base>grant['comparison_seconds']
        save_json(path,candidate,expected=durable)
        state.update(candidate)
        durable.clear()
        durable.update(copy.deepcopy(candidate))
        if exhausted:
            raise RuntimeError('fresh May comparison clock exhausted')

    try:
        if resume:
            with pipeline.timed_operation(work,'source_checkpoint_and_protected_file_authentication'):
                if not state.get('source_proof_sha256') or state['source_proof_sha256']!=digest(proof_path,guard.check):
                    raise ValueError('no authenticated source checkpoint; CSV retry is forbidden')
                pre=json.loads((area/'preflight.json').read_text())
                if digest(area/'preflight.json',guard.check)!=state['preflight_sha256']:
                    raise ValueError('preflight checkpoint changed')
                for name,value in pre['protected_pins'].items():
                    if digest(Path(name),guard.check)!=value:
                        raise ValueError('checkpointed candidate or original evidence changed')
        else:
            authenticate_may_recipe(spec,parent,old,authority,grant,guard.check)
            protected=[work/'accounting.json',parent/'accepted/manifest.json',
                *sorted((parent/'accepted').glob('source_month=*/canonical.parquet')),
                *sorted((work/'staging').glob('source-*.parquet')),*sorted((work/'accepted').rglob('*.parquet'))]
            pins={str(p.resolve()):digest(p,guard.check) for p in protected}
            pre=dict(source_zip_sha256=spec.sha256,source_url=spec.source_url,
                candidate_source_status='UNVERIFIED_CANDIDATE_NOT_ORIGINAL_ANCHOR',
                original_failed_accounting_sha256=original_hash,protected_pins=pins,
                executed_code_hashes=authority['execution_code_hashes'],authorization=grant)
            save_json(area/'preflight.json',pre)
            checkpoint(preflight_sha256=digest(area/'preflight.json',guard.check))
            parent_manifest=json.loads((parent/'accepted/manifest.json').read_text())
            def reserve(count):
                additional=state['additional_reserved_rows']+count
                if (additional>grant['comparison_row_cap'] or old['reserved_rows']+additional>grant['may_row_ceiling']
                    or grant['prior_stage1_reserved_rows']+additional>grant['cumulative_row_ceiling']):
                    raise RuntimeError('fresh May comparison row ceiling')
                checkpoint(additional_reserved_rows=additional,reserved_rows=old['reserved_rows']+additional,
                    cumulative_reserved_rows=grant['prior_stage1_reserved_rows']+additional)
            members=[]
            count=compare_stream(spec,work,Limits(batch_size=old['limits']['batch_size']),reserve,guard.check,
                members,state,start_offset=parent_manifest['parsed_rows'])
            inputs=[*sorted((parent/'accepted').glob('source_month=*/canonical.parquet')),
                    *sorted((work/'staging').glob('source-*.parquet'))]
            proof=dict(proof='FRESH_SOURCE_ALL_FIELDS_VERIFIED_NOT_BACKDATED',source_rows_parsed=count,members=members,
                preflight_sha256=state['preflight_sha256'],parent_manifest_sha256=pins[str((parent/'accepted/manifest.json').resolve())],
                canonical_inputs=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=pins[str(p.resolve())]) for p in inputs])
            save_json(proof_path,proof)
            checkpoint(status='SOURCE_COMPARE_EOF',source_proof_sha256=digest(proof_path,guard.check),source_csv_rows_parsed=count)
            for p in inputs:
                if digest(p,guard.check)!=pins[str(p.resolve())]:
                    raise ValueError('source cache changed during fresh comparison')
            checkpoint(status='SOURCE_VERIFIED')
        attempt=state.get('verification_attempts',0)+1
        proof_work=area/f'verification-{attempt:03d}'
        proof_work.mkdir()
        checkpoint(status='SOURCE_VERIFIED',verification_attempts=attempt)
        prior_addendum=work/'acceptance_accounting.json'
        resume_receipt=None
        if resume and prior_addendum.exists():
            previous=json.loads(prior_addendum.read_text())
            if previous.get('source_proof_sha256')!=state['source_proof_sha256']:
                raise ValueError('interrupted acceptance has a different source proof')
            if (work/'accepted/manifest.json').exists():
                if previous.get('status')!='COMPLETE':
                    pin=previous.get('candidate_manifest_sha256')
                    if not pin or digest(work/'candidate_manifest.json',guard.check)!=pin or digest(work/'accepted/manifest.json',guard.check)!=pin:
                        raise ValueError('interrupted publication lacks an authenticated candidate')
                    prior_addendum.rename(area/f'acceptance-interrupted-{attempt-1:03d}.json')
                    previous.update(status='PENDING_CACHE_CHECK')
                    save_json(prior_addendum,previous)
                    verify_candidate_cache(work,guard.check,'acceptance_accounting.json')
                    previous.update(status='COMPLETE',accepted_manifest_sha256=pin,cache_reuse_verified=True)
                    save_json(prior_addendum,previous)
                cache=pipeline.verify_ingest(work,guard.check)
                checkpoint(status='COMPLETE',accepted_manifest_sha256=previous['accepted_manifest_sha256'])
                previous['elapsed_seconds']=state['elapsed_seconds']
                save_json(prior_addendum,previous)
                return dict(json.loads((work/'accepted/manifest.json').read_text()),accounting=previous,
                    reserved_rows=previous['reserved_rows'],cache_reuse=dict(cache,cache_hit=True,source_rows_parsed_this_operation=0),
                    original_failed_receipt_unchanged=digest(work/'accounting.json',guard.check)==original_hash,
                    resources=guard.measurements())
            if previous.get('status') not in {'FAILED_NO_RETRY','ACTIVE_VERIFICATION_NO_RETRY','PENDING_CACHE_CHECK'}:
                raise ValueError('unsupported interrupted acceptance state')
            resume_receipt=area/f'acceptance-failed-{attempt-1:03d}.json'
            prior_addendum.rename(resume_receipt)
        continuation=dict(grant,prior_may_charged_seconds=start_elapsed,fresh_comparison_receipt=str(path.resolve()),
            verification_work=str(proof_work.resolve()),resume_acceptance_receipt=str(resume_receipt) if resume_receipt else None)
        result=verify_retained_may(spec,parent,work,authority,continuation,guard)
        checkpoint(status='COMPLETE',accepted_manifest_sha256=result['accounting']['accepted_manifest_sha256'])
        result['accounting']['elapsed_seconds']=state['elapsed_seconds']
        save_json(work/'acceptance_accounting.json',result['accounting'])
        return result
    except BaseException as exc:
        if not path.with_suffix('.json.pending').exists():
            checkpoint(status='VERIFICATION_FAILED_SOURCE_CHECKPOINT_RETAINED' if state.get('source_proof_sha256') else 'FAILED_NO_CSV_RETRY',
                error=type(exc).__name__+': '+str(exc))
        raise


def verify_retained_may(spec, parent, work, authority, grant, guard):
    """Prove the completed source/output population; never reconstruct or reparse trips."""
    import pyarrow.parquet as pq

    failed_path=work/"accounting.json"
    failed=json.loads(failed_path.read_text())
    original_hash=digest(failed_path,guard.check)
    receipt=work/"acceptance_accounting.json"
    if failed["status"]!="FAILED_NO_RETRY" or (work/"accepted/manifest.json").exists() or receipt.exists():
        raise ValueError("retained May is not a fresh verification-only continuation")
    comparison_path=Path(grant['fresh_comparison_receipt']) if grant.get('fresh_comparison_receipt') else None
    comparison=json.loads(comparison_path.read_text()) if comparison_path else None
    checkpoint=comparison_path.parent/'source_proof.json' if comparison else work/'source_checkpoint.json'
    anchor=comparison.get('source_proof_sha256') if comparison else failed.get('source_checkpoint_sha256')
    if not anchor or not checkpoint.exists():
        raise ValueError("original source-cache provenance anchor missing; fresh source comparison requires separate row authorization")
    if digest(checkpoint,guard.check)!=anchor:
        raise ValueError("source-cache checkpoint changed")
    if comparison and (comparison_path.resolve()!=(work/'comparison/accounting.json').resolve()
        or comparison['original_failed_accounting_sha256']!=original_hash
        or comparison['status']!='SOURCE_VERIFIED'):
        raise ValueError('fresh comparison checkpoint is not admissible')
    source_checkpoint=json.loads(checkpoint.read_text())
    for item in source_checkpoint["canonical_inputs"]:
        path=Path(item["path"])
        if not path.is_relative_to(work.parent) or path.stat().st_size!=item["bytes"] or digest(path,guard.check)!=item["sha256"]:
            raise ValueError("retained source cache differs from its original anchor")
    state=dict(status="ACTIVE_VERIFICATION_NO_RETRY",reserved_rows=failed["reserved_rows"],
        cumulative_reserved_rows=failed["cumulative_reserved_rows"],data_snapshot_hash=failed["data_snapshot_hash"],
        original_failed_accounting_sha256=original_hash,limits=failed["limits"],
        elapsed_seconds=grant["prior_may_charged_seconds"],source_csv_rows_parsed_this_operation=0)
    if comparison:
        state.update(reserved_rows=comparison['reserved_rows'],cumulative_reserved_rows=comparison['cumulative_reserved_rows'],
            comparison_accounting_path=str(comparison_path.resolve()),source_proof_sha256=anchor,
            limits=dict(failed['limits'],max_rows=grant['may_row_ceiling'],max_seconds=grant['may_total_seconds'],max_disk=6*1024**3))
    save_json(receipt,state)
    try:
        with pipeline.timed_operation(work,'recipe_and_accepted_parent_authentication'):
            parser_hashes,parent_pin=authenticate_may_recipe(spec,parent,failed,authority,grant,guard.check)
            pipeline.verify_ingest(parent,guard.check)
        parent_manifest=json.loads((parent/"accepted/manifest.json").read_text())
        inputs=[next((parent/"accepted").glob("source_month=*/canonical.parquet")),work/"staging/source-000.parquet"]
        protected=inputs+list((work/"accepted").rglob("*.parquet"))+[work/"identities.sqlite",failed_path]
        with pipeline.timed_operation(work,'retained_files_and_pinned_zip_authentication'):
            pins={str(p):digest(p,guard.check) for p in protected}
            audit_archive(spec,Limits(**failed["limits"]),guard.check)
        counts={}
        sql=pipeline.connection(work)
        try:
            for member,n,unique,lower,upper in sql.execute("SELECT source_member,count(*),count(DISTINCT source_row_number),min(source_row_number),max(source_row_number) FROM read_parquet(?) GROUP BY 1",[str(inputs[1])]).fetchall():
                if n!=unique or lower!=1 or upper!=n:
                    raise ValueError("retained member ordinals are incomplete")
                counts[member]=n
        finally:
            sql.close()
        if set(counts)!={m.name for m in spec.members}:
            raise ValueError("retained source member population differs")
        members=source_checkpoint['members'] if comparison else []
        # This is byte verification, not a second CSV parser or row-budget reservation.
        with zipfile.ZipFile(spec.path) as archive:
            for member in spec.members:
                if comparison:
                    observed=next(m for m in members if m['member']==member.name)
                    if observed['parsed_rows']!=counts[member.name] or observed['sha256']!=member.sha256 or not observed['eof']:
                        raise ValueError('fresh EOF checkpoint does not reconcile')
                    continue
                sha=hashlib.sha256()
                size=0
                with archive.open(member.name) as source:
                    while block:=source.read(1024**2):
                        guard.check()
                        sha.update(block)
                        size+=len(block)
                if size!=member.size_bytes or sha.hexdigest()!=member.sha256:
                    raise ValueError("retained source member byte integrity differs")
                members.append(dict(member=member.name,parsed_rows=counts[member.name],bytes=size,
                    sha256=sha.hexdigest(),crc_status="PASS",eof=True,
                    verification_method="FRESH_BYTE_EOF_WITH_RETAINED_LOGICAL_ORDINALS_ZERO_CSV_DECODE"))
        new_rows=pq.ParquetFile(inputs[1]).metadata.num_rows
        total=parent_manifest["parsed_rows"]+new_rows
        verifier_hash=digest(Path(reconcile.__code__.co_filename),guard.check)
        manifest_verifier_hash=digest(Path(pipeline.__file__),guard.check)
        previous=json.loads(Path(grant['resume_acceptance_receipt']).read_text()) if grant.get('resume_acceptance_receipt') else {}
        restored=None
        for kind in ('output_checkpoint','independent_checkpoint'):
            descriptor=previous.get(kind)
            if not descriptor:
                continue
            saved=Path(descriptor['path'])
            if not saved.resolve().is_relative_to((work/'comparison').resolve()) or digest(saved,guard.check)!=descriptor['sha256']:
                raise ValueError('verification phase checkpoint is not authenticated')
            restored=json.loads(saved.read_text())
            if (restored['protected_pins']!=pins or restored['source_proof_sha256']!=anchor
                or restored['verifier_sha256']!=verifier_hash or restored['manifest_verifier_sha256']!=manifest_verifier_hash):
                raise ValueError('verification phase inputs or implementation changed')
            state[kind]=descriptor
            break
        with pipeline.timed_operation(work,'independent_comparison_or_authenticated_checkpoint'):
            metrics=restored['metrics'] if restored else reconcile(spec,work,Path(grant.get('verification_work',work)),total,guard.check,source_paths=inputs)
        proof_work=Path(grant.get('verification_work',work))
        phase=dict(metrics=metrics,protected_pins=pins,source_proof_sha256=anchor,
            verifier_sha256=verifier_hash,manifest_verifier_sha256=manifest_verifier_hash)
        if not restored:
            saved=proof_work/'independent_verification.json'
            save_json(saved,phase)
            state['independent_checkpoint']=dict(path=str(saved.resolve()),sha256=digest(saved,guard.check))
            save_json(receipt,state)
        files=[dict(path=p.relative_to(work/"accepted").as_posix(),bytes=p.stat().st_size,sha256=pins[str(p)])
               for p in sorted((work/"accepted").rglob("*.parquet"))]
        manifest=dict(metrics,status="INITIAL_BATCH_PASS",run_id="may_initial-verified-v1",
            data_snapshot_hash=failed["data_snapshot_hash"],parser_code_hashes=parser_hashes,
            parent_manifest_sha256=parent_pin,policies=pipeline.POLICIES,files=files,
            members=parent_manifest["members"]+members,
            sources=parent_manifest["sources"]+[dict(source_month=spec.source_month,source_url=spec.source_url,zip_sha256=spec.sha256)],
            canonical_inputs=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=pins[str(p)]) for p in inputs],
            source_snapshot_complete=True,not_production_target_data=True,production_eligible_endpoints=0,
            historical_station_validity="NOT_VERIFIED",calendar_window_complete="NOT_VERIFIED",
            provider_timezone_verified=False,provider_checksum="NOT_VERIFIED",remote_byte_identity="NOT_VERIFIED",
            independent_member_list="NOT_VERIFIED",timestamp_policy_basis="OWNER_APPROVED_PROVISIONAL",
            source_rows_parsed_this_operation=source_checkpoint['source_rows_parsed'] if comparison else 0,new_source_rows_original_attempt=new_rows,
            source_eof_basis='Fresh all-field source comparison earned a new durable checkpoint; original missing anchor was not backdated.' if comparison else "Original receipt pins source-checkpoint cache hashes; byte EOF/CRC/SHA reverified now and logical ordinals reconciled from authenticated retained source cache.",
            verification_code_sha256={"continuation":digest(Path(__file__),guard.check),
                "verifier":digest(Path(reconcile.__code__.co_filename),guard.check)})
        from src.v2.data.verification import checkpoint_outputs
        state['output_descriptor'] = dict(path=str((proof_work/'output_descriptor.json').resolve()),
            sha256=checkpoint_outputs(proof_work,manifest,guard.check))
        save_json(receipt,state)
        with pipeline.timed_operation(work,'typed_manifest_verification_or_authenticated_checkpoint'):
            manifest["verification"]=restored['verification'] if restored and 'verification' in restored else pipeline._verify_manifest(work,manifest,guard.check)
        saved=proof_work/'output_verification.json'
        save_json(saved,dict(phase,verification=manifest['verification']))
        # Pin before the remaining authentication loop, not after it can exhaust the clock.
        state['output_checkpoint']=dict(path=str(saved.resolve()),sha256=hashlib.sha256(saved.read_bytes()).hexdigest())
        save_json(receipt,state)
        with pipeline.timed_operation(work,'post_verification_file_authentication'):
            for name,value in pins.items():
                if digest(Path(name),guard.check)!=value:
                    raise ValueError("failed source/output evidence changed during verification")
        save_json(work/"candidate_manifest.json",manifest)
        state.update(status="PENDING_CACHE_CHECK",candidate_manifest_sha256=digest(work/"candidate_manifest.json",guard.check),
            elapsed_seconds=grant["prior_may_charged_seconds"]+guard.measurements()["runtime_seconds"])
        save_json(receipt,state)
        with pipeline.timed_operation(work,'zero_source_reparse_cache_verification'):
            cache=verify_candidate_cache(work,guard.check,"acceptance_accounting.json")
        guard.check()
        with pipeline.timed_operation(work,'atomic_manifest_publication'):
            save_json(work/"accepted/manifest.json",manifest)
            state.update(status="COMPLETE",accepted_manifest_sha256=digest(work/"accepted/manifest.json",guard.check),
                cache_reuse_verified=True,elapsed_seconds=grant["prior_may_charged_seconds"]+guard.measurements()["runtime_seconds"])
            save_json(receipt,state)
        return dict(manifest,cache_reuse=cache,accounting=state,reserved_rows=state["reserved_rows"],
                    original_failed_receipt_unchanged=digest(failed_path,guard.check)==original_hash,
                    resources=guard.measurements())
    except BaseException as exc:
        state.update(status="FAILED_NO_RETRY",error=type(exc).__name__+": "+str(exc),
            elapsed_seconds=grant["prior_may_charged_seconds"]+guard.measurements()["runtime_seconds"])
        save_json(receipt,state)
        raise


def main():
    import psutil
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-retained-may-and-continue-june",action="store_true",required=True)
    parser.parse_args()
    authority=json.loads((ROOT/"artifacts/v2/ingest/may_june_authorization.json").read_text())
    grant=json.loads((ROOT/"artifacts/v2/ingest/may_continuation_authorization.json").read_text())
    for name,value in grant["execution_code_hashes"].items():
        if digest(ROOT/name,lambda:None)!=value:
            raise ValueError("continuation executable differs from its pins")
    closed_path=ROOT/"data/v2/stage1/may_june_accounting.json"
    closed=json.loads(closed_path.read_text())
    if digest(closed_path,lambda:None)!=grant["closed_combined_sha256"] or closed["status"]!="FAILED_NO_RETRY":
        raise ValueError("closed failed accounting changed")
    specs=load_admitted_registry(json.loads((ROOT/"configs/v2/cached_may_june.json").read_text()),authority)
    work=ROOT/"data/v2/stage1/may_initial"
    if psutil.virtual_memory().available<1024**3:
        raise RuntimeError("1 GiB available RAM required before verification launch")
    remaining=3600-grant["prior_may_charged_seconds"]
    guard=BatchGuard(work,authority["proposed_combined_limits"],closed["baseline_disk_bytes"],
        max_seconds=remaining,max_rss=2*1024**3,max_disk=6*1024**3,min_free=10*1024**3,min_available_ram=512*1024**2)
    guard.started-=2
    guard.start()
    try:
        print(f"May verification-only continuation: zero CSV decode, remaining_seconds={remaining:.3f}",flush=True)
        result=verify_retained_may(specs[0],ROOT/"data/v2/stage1/april_fresh_verify_1",work,authority,grant,guard)
        may=dict(month="2026-05",status="PASS_VERIFICATION_ADDENDUM",workspace="data/v2/stage1/may_initial",
            new_source_rows=result["new_source_rows_original_attempt"],reserved_rows=result["reserved_rows"],
            runtime_seconds=result["accounting"]["elapsed_seconds"],manifest_sha256=result["accounting"]["accepted_manifest_sha256"],
            resources=result["resources"],original_attempt="FAILED_PRESERVED",source_csv_rows_reparsed=0)
        save_json(ROOT/"artifacts/v2/ingest/2026-05_batch_result.json",dict(result,batch_controller=may))
        continuation=dict(closed,status="MAY_VERIFIED_JUNE_PENDING",months=[may],
            new_elapsed_seconds=result["accounting"]["elapsed_seconds"],
            continued_from_failed_combined_sha256=grant["closed_combined_sha256"])
        guard.stop()
        print("May accepted after bounded verification; proceeding to first June source attempt",flush=True)
        execute(authority,specs,continuation=continuation)
    finally:
        guard.stop()


if __name__=="__main__":
    main()
