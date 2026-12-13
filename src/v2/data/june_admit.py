"""Admit retained June outputs without source decoding, rebuilding or whole-output copies."""

import json
import sqlite3
import os
from pathlib import Path

from scripts.stage0_audit import digest, LimitExceeded
from scripts.stage0_snapshot import save_json
from src.v2.data import ingest as pipeline
from src.v2.data.recovery import verify_candidate_cache
from src.v2.data.continue_cached import authenticate_may_recipe
from src.v2.data.verification import checkpoint_outputs, reserve_phase


def inherited_clock(work,grant):
    """Carry terminal attempt debt forward; uncertain interruption time is never refunded."""
    import time
    import psutil
    base=grant['prior_june_seconds']
    ceiling=base+grant['additional_seconds']
    closures=[json.loads(p.read_text()) for p in work.glob('attempt-*-closure.json')]
    base=max([base]+[r['elapsed_seconds'] for r in closures])
    launches=sorted(work.glob('launch-*.json'))
    if launches:
        latest=json.loads(launches[-1].read_text())
        if not any(r.get('attempt')==latest['attempt'] for r in closures):
            try:
                if psutil.Process(latest['pid']).create_time()==latest['created']:
                    raise RuntimeError('admission writer is still active')
            except psutil.NoSuchProcess:
                pass
            stop=work/'resource_stop.json'
            if stop.exists():
                stopped=json.loads(stop.read_text())
                runtime=stopped.get('resources',stopped).get('runtime_seconds')
                base=max(base,latest['elapsed_at_run_start']+runtime if runtime is not None else ceiling)
            else:
                base=max(base,latest['elapsed_at_run_start']+time.monotonic()-latest['started_monotonic']
                    if latest['boot_time']==psutil.boot_time() else ceiling)
    return base,max(0,ceiling-base)


def export_identity(ledger, ledger_hash, proof, proof_hash, output, guard):
    """Reuse an independently proven ledger only while both authenticated pins still match."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    if digest(ledger, guard) != ledger_hash or digest(proof, guard) != proof_hash:
        raise ValueError('identity proof or ledger changed')
    expected = json.loads(proof.read_text())
    db = sqlite3.connect(ledger.resolve().as_uri()+'?mode=ro', uri=True)
    schema = pa.schema([('ride_id', pa.string()), ('first_row', pa.int64()), ('conflict', pa.bool_())])
    count = occurrences = conflicts = 0
    try:
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA cache_size=-32768')
        cursor = db.execute('SELECT ride_id,first_row,conflict,occurrences FROM ids')
        with pq.ParquetWriter(output, schema, compression='zstd') as writer:
            while rows := cursor.fetchmany(4096):
                guard()
                if any(not isinstance(r[0],str) or not r[0] or not 1<=r[1]<=expected['source_rows']
                       or r[2] not in (0,1) or r[3]<1 for r in rows):
                    raise ValueError('identity proof contains invalid records')
                writer.write_table(pa.Table.from_pydict(dict(ride_id=[r[0] for r in rows],
                    first_row=[r[1] for r in rows], conflict=[bool(r[2]) for r in rows]), schema=schema))
                count += len(rows); occurrences += sum(r[3] for r in rows); conflicts += sum(r[2] for r in rows)
                if output.stat().st_size > 512*1024**2-2*1024**2:
                    raise LimitExceeded('identity export exceeds reserved 512 MiB')
        if (count != expected['identity_rows'] or occurrences != expected['nonmissing_occurrences']
                or conflicts != expected['conflicting_ride_ids']):
            raise ValueError('identity proof population differs')
        return dict(path=str(output.resolve()),sha256=digest(output,guard),identity_rows=count,
            independent_proof_sha256=proof_hash,ledger_sha256=ledger_hash)
    finally:
        db.close()


def admit(spec, parent, failed, previous, work, grant, guard, *, resume=False):
    """Authenticate old proofs, independently compare retained values, then publish references."""
    state_path = work/'accounting.json'
    if state_path.exists() and not resume:
        raise FileExistsError('admission accounting already exists; no automatic reset or retry')
    with (work/f'writer-{len(list(work.glob("writer-*.json")))+1:03d}.json').open('x') as stream:
        json.dump(dict(pid=os.getpid()), stream); stream.flush(); os.fsync(stream.fileno())
    state = json.loads(state_path.read_text()) if resume else dict(status='ACTIVE_NO_CSV_RECOVERY', reserved_rows=grant['june_reserved_rows'],
        publication_requires_no_resource_stop=True,
        cumulative_reserved_rows=grant['prior_cumulative_reserved_rows'], additional_row_reservations=0,
        source_csv_rows_parsed_this_operation=0, prior_june_seconds=grant['prior_june_seconds'],
        elapsed_seconds=grant['prior_june_seconds'], limits=dict(max_seconds=guard.max_seconds,
            max_disk=guard.max_disk,max_rss=guard.max_rss,min_free=guard.min_free))
    if state['reserved_rows']!=grant['june_reserved_rows'] or state['cumulative_reserved_rows']!=grant['prior_cumulative_reserved_rows']:
        raise ValueError('recovery cannot reset original reservations')
    def checkpoint(**changes):
        state.update(changes,elapsed_seconds=max(state['elapsed_seconds'],grant['prior_june_seconds']+guard.measurements()['runtime_seconds']))
        save_json(state_path,state)
    def save_proof(name,value):
        if (work/name).exists():
            if json.loads((work/name).read_text())==value:
                return dict(path=name,sha256=digest(work/name,guard.check))
            name=Path(name).stem+f'-{len(list(work.glob(Path(name).stem+"*.json")))+1:03d}.json'
        save_json(work/name,value)
        return dict(path=name,sha256=digest(work/name,guard.check))
    def restored(key,scope):
        ref=state.get(key)
        if not ref:
            return None
        file=work/ref['path']
        if file.resolve().parent!=work.resolve() or digest(file,guard.check)!=ref['sha256']:
            raise ValueError('recovery checkpoint pin differs')
        value=json.loads(file.read_text())
        if value['scope']!=scope:
            raise ValueError('recovery checkpoint scope differs')
        return value['result']
    checkpoint()
    try:
        with pipeline.timed_operation(work,'authenticate_retained_proofs_and_original_recipe'):
            for name,value in grant['preserved_small_receipts'].items():
                if digest(Path(name),guard.check)!=value:
                    raise ValueError('preserved original receipt changed')
            prior = json.loads((previous/'accounting.json').read_text())
            proofs = {}
            for key in ('source_checkpoint','identity_checkpoint','finalization_checkpoint'):
                ref=prior[key]; path=previous/ref['path']
                if path.resolve().parent!=previous.resolve() or digest(path,guard.check)!=ref['sha256']:
                    raise ValueError('retained phase proof is not authenticated')
                proofs[key]=json.loads(path.read_text())
            old=json.loads((failed/'accounting.json').read_text())
            if (old['reserved_rows']!=state['reserved_rows'] or old['cumulative_reserved_rows']!=state['cumulative_reserved_rows']
                    or digest(failed/'source_checkpoint.json',guard.check)!=grant['source_checkpoint_sha256']):
                raise ValueError('source accounting or original checkpoint changed')
            source=json.loads((failed/'source_checkpoint.json').read_text())
            hashes,parent_pin=authenticate_may_recipe(spec,parent,old,grant['original_recipe_authority'],grant,guard.check)
            if hashes!=proofs['source_checkpoint']['parser_code_hashes'] or source['parent_manifest_sha256']!=parent_pin:
                raise ValueError('original transformation lineage differs')
            protected=proofs['source_checkpoint']['protected_pins']
            for name,value in protected.items():
                if digest(Path(name),guard.check)!=value:
                    raise ValueError('retained source or accepted parent changed')
            if source['canonical_inputs']!=proofs['source_checkpoint']['canonical_inputs']:
                raise ValueError('canonical source proof inputs differ')
            from src.v2.data.archive import audit_archive
            from src.v2.contracts.archive import Limits
            audit_archive(spec,Limits(**old['limits']),guard.check)
            members=[m for m in source['members'] if m['member'] in {x.name for x in spec.members}]
            if (len(members)!=len(spec.members) or len({m['member'] for m in members})!=len(spec.members)
                    or any(not m['eof'] or m['crc_status']!='PASS' or m['sha256']!=next(x.sha256 for x in spec.members if x.name==m['member'])
                           or m['bytes']!=next(x.size_bytes for x in spec.members if x.name==m['member']) for m in members)):
                raise ValueError('source member integrity is incomplete')
            total=proofs['identity_checkpoint']['source_rows']
            parent_manifest=json.loads((parent/'accepted/manifest.json').read_text())
            if (total!=sum(m['parsed_rows'] for m in source['members'])
                    or total!=parent_manifest['parsed_rows']+source['source_rows_parsed']
                    or source['source_rows_parsed']!=sum(m['parsed_rows'] for m in members)):
                raise ValueError('source/member row accounting differs')
        accepted=previous/'accepted'
        with pipeline.timed_operation(work,'durable_retained_output_descriptor'):
            files=[dict(path=p.relative_to(accepted).as_posix(),bytes=p.stat().st_size,sha256=digest(p,guard.check))
                   for p in sorted(accepted.rglob('*.parquet'))]
            manifest=dict(proofs['finalization_checkpoint'],status='INITIAL_BATCH_PASS',run_id=work.name,
                data_snapshot_hash=old['data_snapshot_hash'],output_root=str(accepted.resolve()),files=files,
                parser_code_hashes=hashes,parent_manifest_sha256=parent_pin,policies=pipeline.POLICIES,
                canonical_inputs=source['canonical_inputs'],members=source['members'],
                sources=parent_manifest['sources']+[dict(source_month=spec.source_month,source_url=spec.source_url,zip_sha256=spec.sha256)],
                source_snapshot_complete=True,not_production_target_data=True,historical_station_validity='NOT_VERIFIED',
                calendar_window_complete='NOT_VERIFIED',provider_timezone_verified=False,provider_checksum='NOT_VERIFIED',
                remote_byte_identity='NOT_VERIFIED',independent_member_list='NOT_VERIFIED',
                timestamp_policy_basis='OWNER_APPROVED_PROVISIONAL',source_rows_parsed_this_operation=0,
                original_june_source_rows=source['source_rows_parsed'],verification_code_hashes=grant['verification_code_hashes'])
            retained=grant.get('retained_admission')
            if retained:
                saved_work=Path(retained['workspace']).resolve()
                if saved_work.parent!=work.resolve().parent or digest(saved_work/'output_descriptor.json',guard.check)!=retained['output_descriptor_sha256']:
                    raise ValueError('retained admission descriptor is not authenticated')
                saved_manifest=json.loads((saved_work/'output_descriptor.json').read_text())
                if any(manifest[k]!=v for k,v in saved_manifest.items() if k not in {'run_id','verification_code_hashes'}):
                    raise ValueError('retained descriptor inputs or output hashes differ')
            if resume:
                if digest(work/'output_descriptor.json',guard.check)!=state['output_descriptor_sha256'] or json.loads((work/'output_descriptor.json').read_text())!=manifest:
                    raise ValueError('retained output descriptor changed during recovery')
            else:
                checkpoint(data_snapshot_hash=old['data_snapshot_hash'],output_descriptor_sha256=checkpoint_outputs(work,manifest,guard.check))
        scope=dict(output_descriptor_sha256=state['output_descriptor_sha256'],verification_code_hashes=grant['verification_code_hashes'])
        with pipeline.timed_operation(work,'reuse_independent_identity_proof'):
            identity=restored('identity_reference',scope)
            if identity is None and retained:
                saved_ref=saved_work/'identity_reference.json'
                if digest(saved_ref,guard.check)!=retained['identity_reference_sha256']:
                    raise ValueError('retained identity reference checkpoint differs')
                saved_identity=json.loads(saved_ref.read_text())
                if saved_identity['scope']['output_descriptor_sha256']!=retained['output_descriptor_sha256']:
                    raise ValueError('retained identity descriptor binding differs')
                identity=saved_identity['result']
                ledger=failed/'identities.sqlite'
                if (identity['ledger_sha256']!=protected[str(ledger.resolve())]
                        or identity['independent_proof_sha256']!=prior['identity_checkpoint']['sha256']):
                    raise ValueError('retained identity independent proof binding differs')
                checkpoint(identity_reference=save_proof('identity_reference.json',dict(scope=scope,result=identity)))
            if identity is not None:
                if digest(Path(identity['path']),guard.check)!=identity['sha256']:
                    raise ValueError('saved identity export bytes changed')
            else:
                reserve_phase(guard,output_bytes=512*1024**2,spill_bytes=1024**3)
                ledger=failed/'identities.sqlite'
                identity=export_identity(ledger,protected[str(ledger.resolve())],previous/'identity_verification.json',
                    prior['identity_checkpoint']['sha256'],work/'identity_reference.parquet',guard.check)
                checkpoint(identity_reference=save_proof('identity_reference.json',dict(scope=scope,result=identity)))
        with pipeline.timed_operation(work,'independent_all_output_value_correspondence'):
            from src.v2.data.source_verify import reconcile
            comparison=restored('correspondence_checkpoint',scope)
            if comparison is None:
                reserve_phase(guard,spill_bytes=1024**3)
                comparison=reconcile(spec,previous,work,total,guard.check,
                    source_paths=[Path(i['path']) for i in source['canonical_inputs']],identity_reference=identity,
                    checkpoint_scope=scope,progress=restored('comparison_progress',scope),
                    on_range=lambda value:checkpoint(comparison_progress=save_proof('comparison_progress.json',dict(scope=scope,result=value))))
            for key in ('parsed_rows','canonical_rows','row_outcomes','logical_content_sha256','endpoint_summary','timestamp_summary','endpoint_by_row_outcome'):
                if comparison[key]!=manifest[key]:
                    raise ValueError('independent output reconciliation differs: '+key)
            if comparison['conflicting_ride_ids']!=proofs['identity_checkpoint']['conflicting_ride_ids']:
                raise ValueError('independent conflicting identity count differs')
            checkpoint(correspondence_checkpoint=save_proof('correspondence.json',dict(scope=scope,result=comparison)))
        with pipeline.timed_operation(work,'typed_manifest_verification'):
            typed=restored('typed_checkpoint',scope)
            manifest['verification']=typed or pipeline._verify_manifest(work,manifest,guard.check)
            checkpoint(typed_checkpoint=save_proof('typed_verification.json',dict(scope=scope,result=manifest['verification'])))
        with pipeline.timed_operation(work,'preservation_and_lineage_post_authentication'):
            for name,value in {**protected,**grant['preserved_small_receipts'],**grant['verification_code_hashes']}.items():
                if digest(Path(name),guard.check)!=value:
                    raise ValueError('preserved artifact or verification code changed')
        save_json(work/'candidate_manifest.json',manifest)
        checkpoint(status='PENDING_CACHE_CHECK',candidate_manifest_sha256=digest(work/'candidate_manifest.json',guard.check))
        with pipeline.timed_operation(work,'zero_source_reparse_cache_verification'):
            cache=restored('cache_checkpoint',scope) or verify_candidate_cache(work,guard.check)
            checkpoint(cache_checkpoint=save_proof('cache_verification.json',dict(scope=scope,result=cache)))
        guard.check()
        with pipeline.timed_operation(work,'atomic_manifest_publication'):
            (work/'accepted').mkdir(exist_ok=True)
            save_json(work/'accepted/manifest.json',manifest)
            checkpoint(status='COMPLETE',cache_reuse_verified=True,
                accepted_manifest_sha256=digest(work/'accepted/manifest.json',guard.check))
        guard.check()
        return dict(manifest,accounting=state,cache_reuse=cache,resources=guard.measurements())
    except BaseException as exc:
        checkpoint(status='FAILED_CHARGED_NO_RETRY',error=type(exc).__name__+': '+str(exc))
        raise


def main():
    import argparse
    import time
    import psutil
    from src.v2.data.cached_batches import ROOT, BatchGuard, load_admitted_registry
    started=time.monotonic()-2
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-approved-june-admission',action='store_true',required=True)
    parser.add_argument('--resume-approved-checkpoints',action='store_true')
    parser.add_argument('--extension-90-minutes',action='store_true')
    args=parser.parse_args()
    grant_path=ROOT/'artifacts/v2/ingest'/('june_verification_extension_authorization.json' if args.extension_90_minutes else 'june_admission_authorization.json')
    grant=json.loads(grant_path.read_text())
    expected_status='OWNER_APPROVED_JUNE_90_MINUTE_VERIFICATION' if args.extension_90_minutes else 'OWNER_APPROVED_JUNE_10_GIB_CHECKPOINT_ADMISSION'
    expected_seconds=5400 if args.extension_90_minutes else 3062.1589809000725
    expected_prior=8400.318240199937 if args.extension_90_minutes else 5338.029267799924
    if (grant['status']!=expected_status
            or grant['additional_seconds']!=expected_seconds or grant['prior_june_seconds']!=expected_prior
            or grant['prior_cumulative_reserved_rows']!=22516000 or grant['june_reserved_rows']!=5390000
            or grant['additional_csv_rows']!=0 or grant['additional_row_reservations']!=0 or grant['downloads']!=0
            or grant['physical_limits']!=dict(june_total_bytes=10*1024**3,max_aggregate_rss_bytes=2*1024**3,
                combined_additional_bytes=14*1024**3,total_retained_bytes=18*1024**3,min_free_bytes=10*1024**3)):
        raise ValueError('grant differs from the exact owner-approved June continuation')
    if args.extension_90_minutes:
        closure_path=ROOT/'artifacts/v2/ingest/june_admission_closure.json'
        closure=json.loads(closure_path.read_text())
        if (digest(closure_path,lambda:None)!=grant['prior_closure_sha256']
                or closure['june_cumulative_seconds']!=grant['prior_june_seconds']
                or closure['stage1_cumulative_charged_seconds']!=grant['prior_stage1_charged_seconds']):
            raise ValueError('extension does not preserve terminal June/Stage 1 debt')
    else:
        closure=json.loads((ROOT/'artifacts/v2/ingest/june_finalization_closure.json').read_text())
        if (closure['unused_extension_seconds']!=grant['additional_seconds']
                or closure['june_cumulative_seconds']!=grant['prior_june_seconds']):
            raise ValueError('remaining runtime differs from preserved failure closure')
    if psutil.virtual_memory().available<1024**3:
        raise RuntimeError('at least 1 GiB available RAM required')
    root=ROOT/'data/v2/stage1'; work=root/('june_admission_2' if args.extension_90_minutes else 'june_admission_1')
    # A new namespace is one attempt, not a way to reset the inherited debt.
    if args.resume_approved_checkpoints:
        if (work/'resource_stop.json').exists():
            raise LimitExceeded('terminal resource boundary remains preserved; no automatic resource retry')
        base,remaining=inherited_clock(work,grant)
        if remaining<=0:
            raise LimitExceeded('June processing clock exhausted; no reset permitted')
    else:
        work.mkdir(exist_ok=False)
        preflight=grant.get('preflight_reserved_seconds',0)
        if not isinstance(preflight,(int,float)) or not 0<=preflight<grant['additional_seconds']:
            raise ValueError('invalid preflight reservation')
        base,remaining=grant['prior_june_seconds']+preflight,grant['additional_seconds']-preflight
    attempt=len(list(work.glob('launch-*.json')))+1
    areas=('june_initial','june_finalize_1','june_admission_1') if args.extension_90_minutes else ('june_initial','june_finalize_1')
    extra=tuple(p for area in areas for p in (root/area).rglob('*') if p.is_file())
    guard=BatchGuard(work,dict(max_total_retained_stage1_disk_bytes=18*1024**3,max_new_disk_bytes=14*1024**3),
        grant['original_disk_baseline_bytes'],max_seconds=remaining,max_rss=2*1024**3,
        max_disk=10*1024**3,min_free=10*1024**3,min_available_ram=512*1024**2,extra_files=extra)
    guard.started=started
    save_json(work/f'launch-{attempt:03d}.json',dict(prior_june_seconds=base,elapsed_at_run_start=base,attempt=attempt,
        interrupted_runtime_upper_seconds=remaining,new_csv_rows=0,new_reservations=0,
        started_monotonic=started,pid=os.getpid(),created=psutil.Process().create_time(),boot_time=psutil.boot_time(),
        authorization_sha256=digest(grant_path,lambda:None)))
    guard.start()
    try:
        with pipeline.timed_operation(work,'execution_lineage_authentication'):
            for name,value in grant['verification_code_hashes'].items():
                if digest(Path(name),guard.check)!=value:
                    raise ValueError('current verification code differs from frozen authorization')
            for ref in grant['original_executed_code'].values():
                if digest(Path(ref['path']),guard.check)!=ref['sha256']:
                    raise ValueError('original executed-code lineage changed')
        authority=json.loads((ROOT/'artifacts/v2/ingest/may_june_authorization.json').read_text())
        spec=load_admitted_registry(json.loads((ROOT/'configs/v2/cached_may_june.json').read_text()),authority)[1]
        result=admit(spec,root/'may_initial',root/'june_initial',root/'june_finalize_1',work,
            dict(grant,prior_june_seconds=base),guard,resume=args.resume_approved_checkpoints)
        guard.check()
        result['resources']=dict(guard.measurements(),peak_total_retained_stage1_disk_bytes=guard.peak_total)
        result['charged_june_seconds']=base+result['resources']['runtime_seconds']
        save_json(ROOT/'artifacts/v2/ingest'/('2026-06_extension_result.json' if args.extension_90_minutes else '2026-06_admission_result.json'),result)
        guard.check()
        print('JUNE ACCEPTED: '+result['accounting']['accepted_manifest_sha256'],flush=True)
    except BaseException as exc:
        path=work/'accounting.json'
        if path.exists():
            state=json.loads(path.read_text())
            save_json(path,dict(state,status='FAILED_CHARGED_NO_RETRY',error=type(exc).__name__+': '+str(exc),
                elapsed_seconds=max(state['elapsed_seconds'],base+guard.measurements()['runtime_seconds'])))
        raise
    finally:
        save_json(work/f'attempt-{attempt:03d}-closure.json',dict(resources=guard.measurements(),attempt=attempt,
            prior_june_seconds=base,elapsed_seconds=base+guard.measurements()['runtime_seconds'],
            cumulative_reserved_rows=22516000,additional_csv_rows=0,additional_row_reservations=0))
        guard.stop()


if __name__=='__main__':
    main()
