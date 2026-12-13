"""One owner-approved fresh May comparison, followed by June only after acceptance."""

import argparse
import copy
import json
from pathlib import Path

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from src.v2.data.cached_batches import ROOT, BatchGuard, execute, load_admitted_registry
from src.v2.data.continue_cached import fresh_compare_may, comparison_elapsed


def run(authority,grant,specs,*,resume=False):
    """Keep the original disk baseline and every failed row/time charge through June."""
    import psutil

    if psutil.virtual_memory().available<1024**3:
        raise RuntimeError('1 GiB available RAM required before launch')
    root=ROOT/'data/v2/stage1'
    closed_path=root/'may_june_accounting.json'
    if digest(closed_path,lambda:None)!=grant['closed_combined_sha256']:
        raise ValueError('original failed combined receipt changed')
    closed=json.loads(closed_path.read_text())
    effective=copy.deepcopy(authority)
    caps=effective['proposed_combined_limits']
    caps.update(max_new_row_reservations=15898000,cumulative_stage1_row_ceiling=23626000,
        max_new_runtime_seconds=grant['may_total_seconds']+3600,
        cumulative_stage1_runtime_upper_seconds=grant['may_total_seconds']+3600+authority.get('prior_history',{}).get('elapsed_seconds',2877.2418560999213))
    work=root/'may_initial'
    current=comparison_elapsed(work,grant) if resume else grant['prior_may_charged_seconds']
    remaining=min(grant['comparison_seconds']-(current-grant['prior_may_charged_seconds']),grant['may_total_seconds']-current)
    if remaining<=0:
        raise RuntimeError('May comparison clock exhausted')
    guard=BatchGuard(work,caps,closed['baseline_disk_bytes'],max_seconds=remaining,max_rss=2*1024**3,
        max_disk=6*1024**3,min_free=10*1024**3,min_available_ram=512*1024**2)
    guard.started-=2
    guard.start()
    try:
        print(f'Fresh May comparison: remaining_seconds={remaining:.3f}; zero source downloads',flush=True)
        result=fresh_compare_may(specs[0],root/'april_fresh_verify_1',work,authority,grant,guard,resume=resume)
        guard.check()
        charged=current+guard.measurements()['runtime_seconds']
        debt=json.loads((work/'comparison/accounting.json').read_text())
        debt['elapsed_seconds']=max(debt['elapsed_seconds'],charged)
        save_json(work/'comparison/accounting.json',debt)
        result['accounting']['elapsed_seconds']=debt['elapsed_seconds']
        save_json(work/'acceptance_accounting.json',result['accounting'])
        may=dict(month='2026-05',status='PASS_FRESH_SOURCE_COMPARISON',workspace='data/v2/stage1/may_initial',
            new_source_rows=result['new_source_rows_original_attempt'],reserved_rows=result['reserved_rows'],
            runtime_seconds=result['accounting']['elapsed_seconds'],resources=guard.measurements(),
            manifest_sha256=result['accounting']['accepted_manifest_sha256'],failed_original_preserved=True)
        save_json(ROOT/'artifacts/v2/ingest/2026-05_batch_result.json',dict(result,batch_controller=may))
        continuation=dict(closed,status='MAY_ACCEPTED_JUNE_PENDING',months=[may],limits=caps,
            new_reserved_rows=result['reserved_rows'],cumulative_reserved_rows=result['accounting']['cumulative_reserved_rows'],
            new_elapsed_seconds=result['accounting']['elapsed_seconds'],
            continued_from_failed_combined_sha256=grant['closed_combined_sha256'])
    except BaseException as exc:
        area=work/'comparison'
        number=len(list(area.glob('failure-metrics-*.json')))+1 if area.exists() else 1
        receipt=area/f'failure-metrics-{number:03d}.json' if area.exists() else work/f'comparison-preflight-failure-{number:03d}.json'
        save_json(receipt,dict(status='BLOCKED_NO_AUTOMATIC_CSV_RETRY',error=type(exc).__name__+': '+str(exc),
            elapsed_at_run_start=current,resources=guard.measurements(),peak_total_retained_stage1_disk_bytes=guard.peak_total))
        raise
    finally:
        guard.stop()
    print('May accepted with source proof and zero-reparse cache; continuing June',flush=True)
    return execute(effective,specs,continuation=continuation)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-approved-comparison-and-june',action='store_true',required=True)
    parser.add_argument('--resume-proof-only',action='store_true')
    parser.add_argument('--authorization',default='may_comparison_authorization.json')
    args=parser.parse_args()
    name=Path(args.authorization)
    if name.name!=args.authorization or name.suffix!='.json':
        raise ValueError('authorization must name a local ingestion receipt')
    grant=json.loads((ROOT/'artifacts/v2/ingest'/name).read_text())
    extension=grant.get('status')=='OWNER_APPROVED_VERIFICATION_EXTENSION'
    allowed_time=(grant.get('extension_prior_may_seconds',0)+1800 if extension else 6407.9408685999224)
    if (grant.get('status') not in {'OWNER_APPROVED_ONE_FRESH_COMPARISON','OWNER_APPROVED_VERIFICATION_EXTENSION'}
        or grant['may_total_seconds']!=allowed_time
        or (extension and grant['comparison_seconds']!=allowed_time-grant['prior_may_charged_seconds'])):
        raise ValueError('extension differs from approved numeric limits')
    if (grant['comparison_row_cap']!=4699000 or grant['may_row_ceiling']!=9398000
        or (not extension and (grant['comparison_seconds']!=3600 or grant['may_total_seconds']!=6407.9408685999224))
        or grant['prior_stage1_reserved_rows']!=12427000 or grant['cumulative_row_ceiling']!=23626000
        or grant['prior_may_charged_seconds']!=2807.9408685999224):
        raise ValueError('amendment differs from approved numeric limits')
    if extension and (not args.resume_proof_only or grant.get('extra_verification_seconds')!=1800
        or grant.get('additional_csv_rows')!=0 or grant['extension_prior_may_seconds']!=6408.011147199897):
        raise ValueError('verification extension permits no source scan or debt reset')
    for name,value in grant['execution_code_hashes'].items():
        if digest(ROOT/name,lambda:None)!=value:
            raise ValueError('execution code differs from frozen approval receipt')
    authority=json.loads((ROOT/'artifacts/v2/ingest/may_june_authorization.json').read_text())
    for name,value in grant['preserved_small_receipts'].items():
        if digest(ROOT/name,lambda:None)!=value:
            raise ValueError('original receipt changed')
    specs=load_admitted_registry(json.loads((ROOT/'configs/v2/cached_may_june.json').read_text()),authority)
    run(authority,grant,specs,resume=args.resume_proof_only)


if __name__=='__main__':
    main()
