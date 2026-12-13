"""One zero-CSV June recovery into a new immutable output version."""

import argparse
import json
import os
import sqlite3
from pathlib import Path

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from src.v2.contracts.archive import Limits
from src.v2.data import ingest as pipeline
from src.v2.data.archive import audit_archive
from src.v2.data.cached_batches import ROOT, BatchGuard, load_admitted_registry
from src.v2.data.continue_cached import authenticate_may_recipe
from src.v2.data.reconcile import finalize_ledger
from src.v2.data.recovery import verify_candidate_cache


def authenticate_identity_ledger(inputs,ledger,work,guard):
    """Prove every ledger value from source caches without rewriting or trusting the ledger."""
    sql=pipeline.connection(work)
    db=sqlite3.connect(Path(ledger).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA cache_size=-32768')
        if db.execute('PRAGMA quick_check').fetchone()[0]!='ok':
            raise ValueError('identity ledger SQLite integrity failure')
        sql.read_parquet([str(p) for p in inputs],hive_partitioning=False).create_view('source')
        total,nonmissing=sql.execute('SELECT count(*),count(ride_id_dedup_key) FROM source').fetchone()
        count=occurrences=conflicts=0
        for part in range(32):
            guard()
            cursor=sql.execute(f'''SELECT ride_id_dedup_key,min(record_index),
                arg_min(content_sha256,record_index),CAST(min(content_sha256)<>max(content_sha256) AS INTEGER),count(*)
                FROM source WHERE ride_id_dedup_key IS NOT NULL AND hash(ride_id_dedup_key)%32={part} GROUP BY 1''')
            while rows:=cursor.fetchmany(500):
                guard()
                expected={r[0]:r[1:] for r in rows}
                actual={r[0]:r[1:] for r in db.execute(
                    'SELECT ride_id,first_row,lower(hex(content_hash)),conflict,occurrences FROM ids WHERE ride_id IN ('+
                    ','.join('?' for _ in rows)+')',[r[0] for r in rows])}
                if actual!=expected:
                    raise ValueError('identity ledger differs from authenticated canonical inputs')
                count+=len(rows)
                occurrences+=sum(r[4] for r in rows)
                conflicts+=sum(r[3] for r in rows)
            print(f'Identity ledger partition verified={part+1}/32',flush=True)
        if occurrences!=nonmissing or db.execute('SELECT count(*) FROM ids').fetchone()[0]!=count:
            raise ValueError('identity ledger population does not reconcile')
        return dict(source_rows=total,identity_rows=count,nonmissing_occurrences=nonmissing,
            missing_ride_id_rows=total-nonmissing,conflicting_ride_ids=conflicts)
    finally:
        db.close()
        sql.close()


def finish(spec,parent,failed,work,authority,grant,guard):
    """Reuse source proof, prove identity state, and admit only a fully verified new version."""
    import pyarrow.parquet as pq

    old=json.loads((failed/'accounting.json').read_text())
    prior=grant['prior_june_seconds']
    path=work/'accounting.json'
    if path.exists() or (work/'writer.lock').exists():
        raise FileExistsError('recovery namespace already used; no accounting reset')
    lock=(work/'writer.lock').open('x')
    lock.write(str(os.getpid())); lock.flush(); os.fsync(lock.fileno())
    state=dict(status='ACTIVE_CHECKPOINT_RECOVERY_NO_CSV',reserved_rows=old['reserved_rows'],
        cumulative_reserved_rows=old['cumulative_reserved_rows'],additional_csv_rows=0,
        additional_row_reservations=0,original_failed_accounting_sha256=digest(failed/'accounting.json',guard.check),
        source_checkpoint_sha256=grant['source_checkpoint_sha256'],
        source_csv_rows_parsed_this_operation=0,data_snapshot_hash=old['data_snapshot_hash'],
        prior_june_seconds=prior,elapsed_seconds=prior,
        limits=dict(old['limits'],max_seconds=prior+grant['additional_seconds'],max_disk=8*1024**3),
        interrupted_additional_runtime_upper_seconds=grant['additional_seconds'])
    save_json(path,state)
    def checkpoint(**changes):
        state.update(changes,elapsed_seconds=prior+guard.measurements()['runtime_seconds'])
        save_json(path,state)
    def pin(name,value):
        target=work/name
        save_json(target,value)
        return dict(path=name,sha256=digest(target,guard.check))
    try:
        with pipeline.timed_operation(work,'checkpoint_recipe_source_and_preserved_bytes_authentication'):
            for name,value in grant['preserved_small_receipts'].items():
                if digest(Path(name) if Path(name).is_absolute() else ROOT/name,guard.check)!=value:
                    raise ValueError('preserved receipt changed')
            cp=failed/'source_checkpoint.json'
            if digest(cp,guard.check)!=old.get('source_checkpoint_sha256') or old['source_checkpoint_sha256']!=grant['source_checkpoint_sha256']:
                raise ValueError('source checkpoint is not authenticated')
            source=json.loads(cp.read_text())
            parser_hashes,parent_pin=authenticate_may_recipe(spec,parent,old,authority,grant,guard.check)
            if source['parent_manifest_sha256']!=parent_pin:
                raise ValueError('source checkpoint parent changed')
            parent_manifest=json.loads((parent/'accepted/manifest.json').read_text())
            members=[m for m in source['members'] if m['member'] in {x.name for x in spec.members}]
            if len(members)!=len(spec.members) or len({m['member'] for m in members})!=len(members):
                raise ValueError('source checkpoint member set differs')
            for member in spec.members:
                observed=next(m for m in members if m['member']==member.name)
                if not observed['eof'] or observed['crc_status']!='PASS' or observed['sha256']!=member.sha256 or observed['bytes']!=member.size_bytes:
                    raise ValueError('source checkpoint member integrity is incomplete')
            inputs=[]
            protected={}
            for item in source['canonical_inputs']:
                p=Path(item['path']).resolve()
                if not p.is_relative_to(failed.parent.resolve()) or p.stat().st_size!=item['bytes'] or digest(p,guard.check)!=item['sha256']:
                    raise ValueError('source checkpoint input bytes changed')
                inputs.append(p); protected[str(p)]=item['sha256']
            total=sum(pq.ParquetFile(p).metadata.num_rows for p in inputs)
            if (sum(m['parsed_rows'] for m in members)!=source['source_rows_parsed']
                or total!=parent_manifest['parsed_rows']+source['source_rows_parsed']
                or sum(m['parsed_rows'] for m in source['members'])!=total
                or old['cumulative_reserved_rows']!=grant['prior_cumulative_reserved_rows']):
                raise ValueError('source checkpoint row accounting differs')
            for accepted in (parent.parent/'april_fresh_verify_1',parent):
                if not accepted.exists():
                    continue
                manifest=json.loads((accepted/'accepted/manifest.json').read_text())
                for item in manifest['files']:
                    p=(accepted/'accepted'/item['path']).resolve()
                    if not p.is_relative_to((accepted/'accepted').resolve()) or p.stat().st_size!=item['bytes'] or digest(p,guard.check)!=item['sha256']:
                        raise ValueError('accepted parent artifact changed')
                    protected[str(p)]=item['sha256']
            for p in [failed/'accounting.json',failed/'source_checkpoint.json',failed/'identities.sqlite',
                      *failed.glob('*.json'),*sorted((failed/'accepted').rglob('*.parquet'))]:
                protected[str(p.resolve())]=digest(p,guard.check)
            audit_archive(spec,Limits(**old['limits']),guard.check)
            checkpoint(source_checkpoint=pin('authenticated_source.json',dict(source_checkpoint_sha256=old['source_checkpoint_sha256'],
                canonical_inputs=source['canonical_inputs'],protected_pins=protected,parser_code_hashes=parser_hashes)))
        with pipeline.timed_operation(work,'independent_identity_ledger_authentication'):
            identity=authenticate_identity_ledger(inputs,failed/'identities.sqlite',work,guard.check)
            if identity['source_rows']!=total:
                raise ValueError('identity ledger source population differs')
            checkpoint(identity_checkpoint=pin('identity_verification.json',identity))
        accepted=work/'accepted'; accepted.mkdir()
        with pipeline.timed_operation(work,'cross_month_finalization_and_output_writes'):
            metrics=finalize_ledger(inputs,failed/'identities.sqlite',accepted,guard.check,batch_size=16384)
            if metrics['parsed_rows']!=total or metrics['duplicate_intersections']['conflicting_ride_ids']!=identity['conflicting_ride_ids']:
                raise ValueError('finalization differs from independent identity/source proof')
            checkpoint(finalization_checkpoint=pin('finalization.json',metrics))
        with pipeline.timed_operation(work,'output_file_authentication'):
            files=[dict(path=p.relative_to(accepted).as_posix(),bytes=p.stat().st_size,sha256=digest(p,guard.check))
                for p in sorted(accepted.rglob('*.parquet'))]
        manifest=dict(metrics,status='INITIAL_BATCH_PASS',run_id=work.name,data_snapshot_hash=old['data_snapshot_hash'],
            parser_code_hashes=parser_hashes,parent_manifest_sha256=parent_pin,policies=pipeline.POLICIES,
            files=files,members=source['members'],canonical_inputs=source['canonical_inputs'],
            sources=parent_manifest['sources']+[dict(source_month=spec.source_month,source_url=spec.source_url,zip_sha256=spec.sha256)],
            source_snapshot_complete=True,not_production_target_data=True,historical_station_validity='NOT_VERIFIED',
            calendar_window_complete='NOT_VERIFIED',provider_timezone_verified=False,provider_checksum='NOT_VERIFIED',
            remote_byte_identity='NOT_VERIFIED',independent_member_list='NOT_VERIFIED',
            timestamp_policy_basis='OWNER_APPROVED_PROVISIONAL',source_rows_parsed_this_operation=0,
            original_june_source_rows=source['source_rows_parsed'],source_checkpoint_sha256=old['source_checkpoint_sha256'],
            verification_code_sha256={'recovery':digest(Path(__file__),guard.check),
                'finalizer':digest(Path(finalize_ledger.__code__.co_filename),guard.check)})
        from src.v2.data.verification import checkpoint_outputs
        checkpoint(output_descriptor_sha256=checkpoint_outputs(work,manifest,guard.check))
        with pipeline.timed_operation(work,'typed_manifest_verification'):
            manifest['verification']=pipeline._verify_manifest(work,manifest,guard.check)
            checkpoint(typed_checkpoint=pin('typed_verification.json',manifest))
        with pipeline.timed_operation(work,'preserved_input_and_parent_post_authentication'):
            for name,value in protected.items():
                if digest(Path(name),guard.check)!=value:
                    raise ValueError('preserved source/accepted/failed bytes changed')
        save_json(work/'candidate_manifest.json',manifest)
        checkpoint(status='PENDING_CACHE_CHECK',candidate_manifest_sha256=digest(work/'candidate_manifest.json',guard.check))
        with pipeline.timed_operation(work,'zero_source_reparse_cache_verification'):
            cache=verify_candidate_cache(work,guard.check)
        guard.check()
        with pipeline.timed_operation(work,'atomic_manifest_publication'):
            save_json(accepted/'manifest.json',manifest)
            checkpoint(status='COMPLETE',cache_reuse_verified=True,
                accepted_manifest_sha256=digest(accepted/'manifest.json',guard.check))
        return dict(manifest,accounting=state,cache_reuse=cache,resources=guard.measurements())
    except BaseException as exc:
        checkpoint(status='FAILED_NO_RETRY',error=type(exc).__name__+': '+str(exc))
        raise
    finally:
        lock.close()
        (work/'writer.lock').unlink()


def main():
    import psutil
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-approved-june-finalization',action='store_true',required=True)
    parser.parse_args()
    grant=json.loads((ROOT/'artifacts/v2/ingest/june_finalization_authorization.json').read_text())
    if (grant.get('status')!='OWNER_APPROVED_JUNE_CHECKPOINT_FINALIZATION' or grant['additional_seconds']!=4800
        or grant['additional_csv_rows']!=0 or grant['prior_june_seconds']!=3600.1882486999966
        or grant['prior_cumulative_reserved_rows']!=22516000):
        raise ValueError('authority differs from approved June-only extension')
    for name,value in grant['execution_code_hashes'].items():
        if digest(ROOT/name,lambda:None)!=value:
            raise ValueError('execution code differs from frozen grant')
    if psutil.virtual_memory().available<1024**3:
        raise RuntimeError('1 GiB available RAM required before launch')
    root=ROOT/'data/v2/stage1'
    failed=root/'june_initial'; parent=root/'may_initial'; work=root/'june_finalize_1'
    work.mkdir(exist_ok=False)
    authority=json.loads((ROOT/'artifacts/v2/ingest/may_verification_extension-001.json').read_text())
    original_authority=json.loads((ROOT/'artifacts/v2/ingest/may_june_authorization.json').read_text())
    spec=load_admitted_registry(json.loads((ROOT/'configs/v2/cached_may_june.json').read_text()),original_authority)[1]
    extra=tuple(p for p in failed.rglob('*') if p.is_file())
    physical={k:original_authority['proposed_combined_limits'][k] for k in
        ('max_total_retained_stage1_disk_bytes','max_new_disk_bytes')}
    guard=BatchGuard(work,physical,grant['original_disk_baseline_bytes'],
        max_seconds=4800,max_rss=2*1024**3,max_disk=8*1024**3,min_free=10*1024**3,
        min_available_ram=512*1024**2,extra_files=extra)
    guard.started-=2
    guard.start()
    try:
        result=finish(spec,parent,failed,work,authority,grant,guard)
        guard.check()
        result['resources']=guard.measurements()
        result['resources']['peak_total_retained_stage1_disk_bytes']=guard.peak_total
        result['charged_june_seconds']=grant['prior_june_seconds']+result['resources']['runtime_seconds']
        save_json(ROOT/'artifacts/v2/ingest/2026-06_finalization_result.json',result)
        print(f'Accepted June: source_rows={result["original_june_source_rows"]:,}; zero CSV reparse; manifest={result["accounting"]["accepted_manifest_sha256"]}',flush=True)
    finally:
        guard.stop()


if __name__=='__main__':
    main()
