"""October-only registered scratch cleanup, using the existing exact-file deleter."""

import json
import os
from pathlib import Path

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from scripts.stage1_cleanup import delete_exact, identity
from scripts.stage1_october import AUTH, RAW, WORK, OctoberGuard
from src.v2.contracts.archive import ArchiveSpec,Limits
from src.v2.data import collections as logical,fresh


def verify_source_cache(work,guard):
    """Exercise the genuine parsed-cache branch with no permission to reserve rows."""
    work=Path(work);proof=json.loads((work/'source_proof.json').read_text())
    spec=ArchiveSpec.from_dict(json.loads((work/'archive_spec.json').read_text()))
    def refuse_rows(count):
        raise ValueError('cache check must not reserve or reparse source rows')
    actual=fresh.parse_source(work,spec,Limits(),guard,refuse_rows,
        first=proof['first_record_index'],budget_gate=proof.get('budget_gate'))
    if actual!=logical._pin(work/'source_proof.json',guard.check):
        raise ValueError('parsed source cache proof differs')
    return actual


def collect_dependencies(value,base):
    result=set()
    def collect(item):
        if isinstance(item,dict):
            for key,child in item.items():
                # These describe discovery/ownership scope, not reader inputs.
                if key not in {'root','roots','work','namespaces'}:collect(child)
        elif isinstance(item,list):
            for child in item:collect(child)
        elif isinstance(item,str):
            try:
                path=Path(item);path=path if path.is_absolute() else base/path
                if path.exists():result.add(path.resolve())
            except (ValueError,OSError):pass
    collect(value)
    return result


def plan_files(work,registration,dependencies,registered_ns,guard):
    """Select exact disposable objects; filenames and registration are not enough."""
    work=Path(work).resolve();rows=[]
    for namespace in registration['namespaces']:
        base=logical._safe(work/namespace['path'],work)
        if base==work or namespace['kind'] not in {'SYNTHETIC_TEST_BULK','DUCKDB_SPILL'}:
            raise ValueError('unsupported scratch ownership boundary')
        pending=[base] if base.exists() else []
        while pending:
            folder=pending.pop();logical._safe(folder,work)
            with os.scandir(folder) as entries:
                for entry in entries:
                    info=entry.stat(follow_symlinks=False)
                    if getattr(info,'st_file_attributes',0)&1024 or entry.is_symlink():
                        continue  # A nested test junction is retained, never traversed or deleted.
                    path=logical._safe(Path(entry.path),work)
                    if entry.is_dir(follow_symlinks=False):pending.append(path);continue
                    if not entry.is_file(follow_symlinks=False):raise ValueError('unknown scratch file type')
                    if (path.suffix not in set(namespace['allowed_extensions']) & {'.parquet','.sqlite','.zip','.tmp','.pending'}
                            or any(s in {'.json','.jsonl'} for s in path.suffixes)):
                        continue
                    if any(path==p or path.is_relative_to(p) for p in dependencies):continue
                    info=path.stat()
                    if getattr(info,'st_birthtime_ns',info.st_ctime_ns)<registered_ns:
                        raise ValueError('candidate predates registration')
                    guard()
                    rows.append(dict(path=str(path),classification='SAFE_DISPOSABLE',
                        ownership_verified=True,dependency_checked=True,preservation_required=False,
                        dependencies=[],identity=identity(info),sha256=digest(path,guard),kind=namespace['kind']))
    return rows


def execute():
    import psutil
    grant=json.loads(AUTH.read_text())
    guard=OctoberGuard(WORK,grant,[RAW,RAW.with_suffix(RAW.suffix+'.october.partial')])
    state=json.loads((WORK/'budget.json').read_text())
    if state.get('status')!='COMPLETE' or not state.get('finalized') or not state.get('public_cache_verified'):
        raise ValueError('October must pass acceptance, recovery and public cache before cleanup')
    launch=json.loads((WORK/'launch-001.json').read_text())
    own_processes={os.getpid(),*[p.pid for p in psutil.Process().parents()]}
    def idle():
        if (WORK.parent/'source_once_writer.lock').exists():return False
        try:
            if psutil.Process(launch['pid']).create_time()==launch['created']:return False
        except psutil.NoSuchProcess:pass
        for process in psutil.process_iter(['pid','name','cmdline']):
            if process.info['pid'] in own_processes:continue
            if (process.info['name'] or '').lower().startswith('python'):
                command=' '.join(process.info['cmdline'] or [])
                if str(WORK).lower() in command.lower() or 'scripts.stage1_october' in command:
                    return False
        return True
    if not idle():raise ValueError('relevant worker is active or uncertain')
    guard.start()
    try:
        guard.begin_phase('registered_scratch_cleanup_v2',600,'Exact registered-file checks and authenticated readers',
            3,'Durable intent/outcome journal; uncertain outcomes stop without retry')
        ref=logical._pin(WORK/'accepted/manifest.json',guard.check)
        manifests=logical._chain(ref,guard.check)
        source_cache=verify_source_cache(WORK,guard)
        transfer=json.loads((WORK/'transfer_complete.json').read_text())
        if digest(RAW,guard.check)!=transfer['sha256']:
            raise ValueError('retained raw ZIP differs from accepted transfer')
        registration_path=WORK/'scratch_registration.json'
        registration=json.loads(registration_path.read_text())
        if registration['boundary']!=str(WORK.resolve()):raise ValueError('registered boundary differs')
        namespaces=[logical._safe(WORK/n['path'],WORK) for n in registration['namespaces']]
        dependencies=set();evidence=[]
        for file in WORK.rglob('*.json'):
            if file==registration_path or file.is_relative_to(WORK/'tests'):continue
            logical._safe(file,WORK);value=json.loads(file.read_text())
            dependencies.update(collect_dependencies(value,file.parent))
            evidence.append(logical._pin(file,guard.check))
        for manifest in manifests:
            dependencies.update(collect_dependencies(manifest,WORK.parent))
        rows=plan_files(WORK,registration,dependencies,registration_path.stat().st_mtime_ns,guard.check)
        census=WORK/'cleanup2_plan.json'
        if census.exists():raise ValueError('cleanup already planned; reconcile existing journal before retry')
        save_json(census,dict(registration=logical._pin(registration_path,guard.check),
            accepted=ref,dependencies_checked=len(dependencies),evidence=evidence,files=rows))
        save_json(WORK/'retired_synthetic_roots-v2.json',dict(namespaces=[str(n) for n in namespaces],
            note='Registered synthetic bulk is retired after passed tests; retained test manifests are historical evidence, not operational collections.'))
        journal=WORK/'cleanup2_events.jsonl';results=[]
        for row in rows:
            guard.check();results.append(delete_exact(WORK,row,journal,idle=idle))
        logical._chain(ref,guard.check)
        if verify_source_cache(WORK,guard)!=source_cache:
            raise ValueError('post-cleanup parsed cache differs')
        current=json.loads((WORK/'budget.json').read_text())
        if any(current[k]!=state[k] for k in ('reserved_rows','source_csv_rows_parsed','cumulative_inherited_rows')):
            raise ValueError('cleanup or cache checks changed source accounting')
        result=dict(status='PASS_SCOPED_OCTOBER_SCRATCH_CLEANUP',accepted=ref,
            deleted_files=sum(r['status']=='DELETED' for r in results),
            deleted_bytes=sum(r['deleted_bytes'] for r in results),resources=guard.measurements(),
            raw_and_april_may_june_untouched=True,accounting_refunded=False,
            post_cleanup_public_cache_zero_source_reparse=True)
        result['parsed_cache_zero_source_reparse']=source_cache
        save_json(WORK/'cleanup2_result.json',result)
        print(json.dumps(result),flush=True)
    finally:guard.stop()


def main(argv=None):
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute',action='store_true',required=True)
    parser.parse_args(argv)
    execute()


if __name__=='__main__':main()
