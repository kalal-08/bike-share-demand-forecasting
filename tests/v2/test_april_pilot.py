"""Budget-gated publication must survive true process exits, not only exceptions."""

import json
from pathlib import Path

import pytest

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from tests.v2.test_collections import month_object, publish


def test_reader_requires_complete_budget_and_no_terminal_stop(tmp_path,month_object):
    from src.v2.data.collections import read_collection
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    path=Path(proof['path']); value=json.loads(path.read_text())
    work=tmp_path/'a';work.mkdir()
    value['budget_gate']=dict(path=str(work/'budget.json'),authorization_sha256='a'*64)
    save_json(path,value);proof['sha256']=digest(path,lambda:None)
    save_json(work/'budget.json',dict(status='PENDING'))
    ref=publish(tmp_path,'a',proof)
    with pytest.raises(ValueError,match='budget'):
        list(read_collection(ref,lambda:None))
    save_json(work/'budget.json',dict(status='COMPLETE',authorization_sha256='a'*64,
        accepted_manifest_sha256=ref['sha256']))
    assert len(list(read_collection(ref,lambda:None)))==1
    save_json(work/'resource_stop.json',dict(reason='runtime ceiling'))
    with pytest.raises(ValueError,match='budget'):
        list(read_collection(ref,lambda:None))


def test_pilot_guard_reserves_new_owned_space_without_metering_parent_as_month(tmp_path):
    from src.v2.data.april_pilot import PilotGuard
    root=tmp_path/'stage1';root.mkdir();work=root/'pilot';work.mkdir()
    with (root/'old.bin').open('wb') as stream:stream.truncate(64*1024**2)
    guard=PilotGuard(root,work,dict(max_rss=2*1024**3,total_stage1_bytes=8*1024**3,
        additional_stage1_bytes=8*1024**3,original_baseline_bytes=0,new_pilot_bytes=32*1024**2,
        min_free=1,min_available_runtime=0),60)
    guard.check()
    with pytest.raises(Exception,match='pilot'):
        guard.reserve_additional(32*1024**2)
    assert (root/'old.bin').stat().st_size==64*1024**2


@pytest.mark.parametrize('boundary',['logical_reader.json','identity_descriptor.json','verification.json','manifest.json','partial_identity'])
def test_abrupt_exit_preserves_lock_and_recovers_only_anchored_identity(tmp_path,month_object,boundary):
    import subprocess
    import sys
    from src.v2.data import collections
    from src.v2.data.april_pilot import handoff_owned_lock
    from tests.v2.test_logical_ordering import shuffle
    proof=month_object('2026-04',[dict(ride_id='a'),dict(ride_id='b')],1)
    proof=shuffle(proof,[1,0])
    work=tmp_path/'a';work.mkdir()
    path=Path(proof['path']);value=json.loads(path.read_text())
    gate=dict(path=str(work/'budget.json'),authorization_sha256='a'*64)
    value['budget_gate']=gate;save_json(path,value);proof['sha256']=digest(path,lambda:None)
    save_json(work/'budget.json',dict(status='PENDING'))
    inputs=tmp_path/'inputs.json';save_json(inputs,dict(proof=proof,work=str(work),boundary=boundary))
    script='''import json,os,sys
from pathlib import Path
from scripts.stage0_snapshot import ResourceGuard
from src.v2.data import collections as c
d=json.loads(Path(sys.argv[1]).read_text());w=Path(d['work'])
def abrupt_exit():
 if os.name=='nt':
  # Terminate without DLL detach: the fixture tests durable boundaries, not native-library shutdown.
  import ctypes
  kernel=ctypes.WinDLL('kernel32',use_last_error=True)
  kernel.GetCurrentProcess.restype=ctypes.c_void_p
  kernel.TerminateProcess.argtypes=[ctypes.c_void_p,ctypes.c_uint]
  if not kernel.TerminateProcess(kernel.GetCurrentProcess(),83):raise ctypes.WinError(ctypes.get_last_error())
 os._exit(83)
original=c.save_json
def save(p,v,**kw):
 original(p,v,**kw)
 if p.name==d['boundary']:abrupt_exit()
c.save_json=save
if d['boundary']=='partial_identity':
 c.canonicalize=lambda *a:abrupt_exit()
guard=ResourceGuard(w.parent,max_disk=2*1024**3,min_free=1)
p=Path(d['proof']['path']);v=json.loads(p.read_text())
v['logical_reader']=c.prepare_reader(w,v,guard,first=1)
c.save_json(p,v)
c.publish_collection(w,c._pin(p,guard.check),guard,identity_bytes=4*1024**2)
'''
    result=subprocess.run([sys.executable,'-B','-c',script,str(inputs)],timeout=30,capture_output=True)
    assert result.returncode==83,result.stderr.decode()
    lock=tmp_path/'source_once_writer.lock'
    identity_hash=digest(work/'identity.sqlite',lambda:None) if (work/'identity.sqlite').exists() else None
    if boundary=='logical_reader.json':
        assert not lock.exists() and identity_hash is None
        value=json.loads(path.read_text())
        value['logical_reader']=collections.prepare_reader(work,value,
            __import__('scripts.stage0_snapshot',fromlist=['ResourceGuard']).ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1),first=1)
        save_json(path,value)
    else:
        before=lock.read_bytes();handoff_owned_lock(tmp_path,work,gate)
        assert not lock.exists() and (work/'archived-writer-001.json').read_bytes()==before
    proof=collections._pin(path,lambda:None)
    if boundary=='partial_identity':
        with pytest.raises(ValueError,match='uncheckpointed'):
            publish(tmp_path,'a',proof)
    else:
        ref=publish(tmp_path,'a',proof)
        with pytest.raises(ValueError,match='budget'):
            list(collections.read_collection(ref,lambda:None))
        save_json(work/'budget.json',dict(status='COMPLETE',authorization_sha256='a'*64,
            accepted_manifest_sha256=ref['sha256']))
        assert [r['ride_id_raw'] for r in collections.read_collection(ref,lambda:None)]==['a','b']
    if identity_hash is not None:assert digest(work/'identity.sqlite',lambda:None)==identity_hash
    lock.write_text('preexisting-unknown-owner')
    with pytest.raises(ValueError,match='unknown'):
        handoff_owned_lock(tmp_path,work,gate)
    assert lock.read_text()=='preexisting-unknown-owner'


def test_exact_equivalence_detects_directional_value_changes(archive_factory,trip,tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from src.v2.contracts.archive import ArchiveSpec,Limits
    from src.v2.data import ingest,april_pilot,collections
    spec=ArchiveSpec.from_dict(archive_factory([('a.csv',[trip,dict(trip,ride_id='b',end_station_id='')])]))
    legacy=tmp_path/'old';ingest.ingest([spec],legacy,Limits(batch_size=2))
    work=tmp_path/'new';work.mkdir()
    canonical=legacy/'accepted/source_month=2026-04/canonical.parquet'
    old=json.loads((legacy/'accepted/manifest.json').read_text())
    proof=work/'proof.json';save_json(proof,dict(source_month='2026-04',policies=ingest.POLICIES,
        source_snapshot_complete=True,transformation_sha256='a'*64,
        canonical_inputs=[collections._pin(canonical,lambda:None)],
        members=[dict(m,archive_sha256=spec.sha256) for m in old['members']]))
    ref=collections.publish_collection(work,collections._pin(proof,lambda:None),
        __import__('scripts.stage0_snapshot',fromlist=['ResourceGuard']).ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1),identity_bytes=4*1024**2)
    manifest=json.loads(Path(ref['path']).read_text())
    state={}
    assert april_pilot.equivalence(manifest,legacy,work,lambda:None,state)['missing_station_assignments']=={'arrivals':1}
    path=legacy/'accepted/quality.parquet';table=pq.ParquetFile(path).read()
    idx=table.schema.get_field_index('raw_station_id')
    pq.write_table(table.set_column(idx,table.schema.field(idx),pa.array(['invented']*table.num_rows)),path)
    with pytest.raises(ValueError,match='quality'):
        april_pilot.equivalence(manifest,legacy,work,lambda:None,{})


@pytest.mark.parametrize('post_commit_failure',[False,True])
def test_full_bridge_and_budget_admission_preserve_legacy(archive_factory,trip,tmp_path,monkeypatch,post_commit_failure):
    import shutil
    from src.v2.contracts.archive import ArchiveSpec,Limits
    from src.v2.data import ingest,april_pilot,collections
    spec=ArchiveSpec.from_dict(archive_factory([('a.csv',[trip,dict(trip,ride_id='b',start_station_id='')])]))
    legacy=tmp_path/'legacy';ingest.ingest([spec],legacy,Limits(batch_size=2))
    manifest=json.loads((legacy/'accepted/manifest.json').read_text())
    manifest['proof']='FRESH_PINNED_SOURCE_ALL_FIELDS_AND_OUTCOMES'
    save_json(legacy/'accepted/manifest.json',manifest)
    receipt=json.loads((legacy/'accounting.json').read_text())
    receipt['accepted_manifest_sha256']=digest(legacy/'accepted/manifest.json',lambda:None)
    save_json(legacy/'accounting.json',receipt)
    raw=tmp_path/'data/raw';raw.mkdir(parents=True);shutil.copyfile(spec.path,raw/'202604-citibike-tripdata.zip')
    reports=tmp_path/'artifacts/v2/ingest';reports.mkdir(parents=True)
    save_json(reports/'fresh_verification_authorization.json',dict(executed_code_hashes=manifest['parser_code_hashes']))
    source_root=Path(ingest.__file__).resolve().parents[3]
    grant=dict(expected_rows=2,expected_quality=4,authorization_sha256='c'*64,inherited_authentic_seconds=0,
        preserved_small_pins={str(legacy/'accounting.json'):digest(legacy/'accounting.json',lambda:None),
            str(legacy/'accepted/manifest.json'):receipt['accepted_manifest_sha256']},verification_code_hashes={},
        original_recipe_files={n:dict(path=str(source_root/n),sha256=h) for n,h in manifest['parser_code_hashes'].items()},
        limits=dict(sqlite_bytes=4*1024**2,max_rss=2*1024**3,total_stage1_bytes=8*1024**3,
            additional_stage1_bytes=8*1024**3,original_baseline_bytes=0,new_pilot_bytes=2*1024**3,
            min_free=1,min_available_runtime=0))
    work=tmp_path/'pilot';work.mkdir()
    save_json(work/'budget.json',dict(authentic_charged_seconds=0))
    before={str(p):digest(p,lambda:None) for p in legacy.rglob('*') if p.is_file()}
    monkeypatch.setattr(april_pilot,'ROOT',tmp_path)
    guard=april_pilot.PilotGuard(tmp_path,work,grant['limits'],60)
    if post_commit_failure:
        real_check=guard.check
        def fail_when_committed():
            if json.loads((work/'budget.json').read_text()).get('status')=='COMPLETE':
                raise RuntimeError('post-commit boundary')
            return real_check()
        monkeypatch.setattr(guard,'check',fail_when_committed)
        with pytest.raises(RuntimeError,match='post-commit'):
            april_pilot.execute(work,legacy,grant,guard)
        ref=collections._pin(work/'accepted/manifest.json',lambda:None)
        with pytest.raises(ValueError,match='budget'):
            list(collections.read_collection(ref,lambda:None))
    else:
        result=april_pilot.execute(work,legacy,grant,guard)
        assert result['equivalence']['canonical']==2
        assert result['equivalence']['quality']==4
        assert len(list(collections.read_collection(result['accepted'],lambda:None)))==2
        assert list(work.glob('*.parquet'))==[]
    assert before=={p:digest(Path(p),lambda:None) for p in before}
