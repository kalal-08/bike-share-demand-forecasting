"""Independent reconciliation must remain exact without one SQL read per ride."""

import json
import subprocess
import sys
from functools import wraps
from pathlib import Path

import pytest

from scripts.stage0_snapshot import ResourceGuard
from src.v2.data import collections
from tests.v2.test_collections import month_object, publish


def test_identity_build_reports_committed_progress_and_phase_bounds(tmp_path,month_object):
    proof=month_object('2026-06',[dict(ride_id='a'),dict(ride_id='b')],1)
    guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    phases=[];progress=[]
    guard.begin_phase=lambda phase,*args:phases.append(phase)
    guard.progress=lambda phase,completed,**details:progress.append((phase,completed,details))
    collections.publish_collection(tmp_path/'june',proof,guard,identity_bytes=4*1024**2)
    assert phases==['identity_build','identity_verification']
    committed=[p for p in progress if p[0]=='identity_build']
    assert committed[-1][1]==2 and committed[-1][2]['partial_resumable'] is False


def test_independent_verification_bounds_sql_reads_per_batch(tmp_path,month_object,monkeypatch):
    proof=month_object('2026-05',[dict(ride_id=f'ride-{n}') for n in range(1001)],1)
    ref=publish(tmp_path,'may',proof)
    manifest=json.loads(Path(ref['path']).read_text())
    original=collections.sqlite3.connect;statements=[]
    def traced(*args,**kwargs):
        db=original(*args,**kwargs);db.set_trace_callback(statements.append);return db
    monkeypatch.setattr(collections.sqlite3,'connect',traced)
    result=collections._verify_identity(manifest,[],tmp_path/'may',
        ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1))
    assert result['status']=='PASS' and result['identity_rows']==1001
    # A point query per key scales into millions of reads on authentic months.
    assert sum(s.lstrip().upper().startswith('SELECT') for s in statements)<150


def test_completed_partition_resumes_without_another_identity_build(tmp_path,month_object,monkeypatch):
    proof=month_object('2026-05',[dict(ride_id=f'ride-{n}') for n in range(65)],1)
    work=tmp_path/'may';guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    def interrupt(phase,completed,**details):
        if phase=='identity_verification' and details.get('partitions_complete')==1:
            raise RuntimeError('interrupted after durable partition')
    guard.progress=interrupt
    with pytest.raises(RuntimeError,match='interrupted after durable partition'):
        collections.publish_collection(work,proof,guard,identity_bytes=4*1024**2)
    identity_before=(work/'identity.sqlite').read_bytes()
    assert not (work/'accepted/manifest.json').exists()
    original=collections.connection;executed=[]
    class Traced:
        def __init__(self,db):self.db=db
        def __getattr__(self,name):return getattr(self.db,name)
        def execute(self,query,*args,**kwargs):
            if 'hash(ride_id_dedup_key)%32' in query:executed.append(args[0][0])
            return self.db.execute(query,*args,**kwargs)
    @wraps(original)
    def traced_connection(work):return Traced(original(work))
    monkeypatch.setattr(collections,'connection',traced_connection)
    ref=collections.publish_collection(work,proof,
        ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1),identity_bytes=4*1024**2)
    assert executed==list(range(1,32))
    assert (work/'identity.sqlite').read_bytes()==identity_before
    result=json.loads((work/'verification.json').read_text())['result']
    assert result['identity_rows']==65 and result['reused_partitions']==1
    assert len(list(collections.read_collection(ref,lambda:None)))==65


def test_partition_recovery_refuses_a_modified_proof(tmp_path,month_object):
    proof=month_object('2026-05',[dict(ride_id='ride')],1)
    work=tmp_path/'may';guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    def interrupt(phase,completed,**details):
        if details.get('partitions_complete')==1:raise RuntimeError('stop')
    guard.progress=interrupt
    with pytest.raises(RuntimeError,match='stop'):
        collections.publish_collection(work,proof,guard,identity_bytes=4*1024**2)
    state=json.loads((work/'accounting.json').read_text())
    pin=next(iter(state['identity_partition_checkpoints'].values()))['0']
    Path(pin['path']).write_text('{}',encoding='utf-8')
    with pytest.raises(ValueError,match='artifact size/hash differs'):
        collections.publish_collection(work,proof,
            ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1),identity_bytes=4*1024**2)


def test_changed_engine_wrapper_invalidates_partition_proofs_not_parsed_objects(tmp_path,month_object,monkeypatch):
    proof=month_object('2024-10',[dict(ride_id='a'),dict(ride_id='b')],1)
    engine=tmp_path/'engine.py'
    source='from src.v2.data.ingest import connection as original\ndef connect(work):\n    return original(work)\n'
    engine.write_text(source,encoding='utf-8');namespace={}
    exec(compile(source,str(engine),'exec'),namespace)
    monkeypatch.setattr(collections,'connection',namespace['connect'])
    work=tmp_path/'october';guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    def stop(phase,completed,**details):
        if details.get('partitions_complete')==1:raise RuntimeError('after first partition')
    guard.progress=stop
    with pytest.raises(RuntimeError,match='after first partition'):
        collections.publish_collection(work,proof,guard,identity_bytes=4*1024**2)
    before=(work/'identity.sqlite').read_bytes()
    parsed=next((tmp_path/'source-2024-10').glob('*.parquet'));parsed_before=parsed.read_bytes()
    engine.write_text(source+'# Engine revision invalidates verification only.\n',encoding='utf-8')
    collections.publish_collection(work,proof,
        ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1),identity_bytes=4*1024**2)
    result=json.loads((work/'verification.json').read_text())['result']
    assert result['reused_partitions']==0 and result['identity_rows']==2
    assert (work/'identity.sqlite').read_bytes()==before and parsed.read_bytes()==parsed_before


def test_partition_checkpoint_survives_abrupt_process_exit(tmp_path,month_object):
    proof=month_object('2026-05',[dict(ride_id=f'ride-{n}') for n in range(65)],1)
    code='''
import ctypes,json,os,sys
from pathlib import Path
from scripts.stage0_snapshot import ResourceGuard,save_json
from src.v2.data.collections import publish_collection
root=Path(sys.argv[1]);guard=ResourceGuard(root,max_disk=2*1024**3,min_free=1)
save_json(root/'owned-child.json',dict(pid=os.getpid(),parent_pid=os.getppid()))
def stop(phase,completed,**details):
    if details.get('partitions_complete')==1:
        if os.name=='nt':
            kernel=ctypes.WinDLL('kernel32',use_last_error=True)
            kernel.GetCurrentProcess.restype=ctypes.c_void_p
            kernel.TerminateProcess.argtypes=[ctypes.c_void_p,ctypes.c_uint]
            kernel.TerminateProcess(kernel.GetCurrentProcess(),83)
        os._exit(83)
guard.progress=stop
publish_collection(root/'may',json.loads(sys.argv[2]),guard,identity_bytes=4*1024**2)
'''
    process=subprocess.Popen([sys.executable,'-B','-c',code,str(tmp_path),json.dumps(proof)])
    assert process.wait(timeout=30)==83
    work=tmp_path/'may';before=(work/'identity.sqlite').read_bytes()
    # Preserve the dead test-owned lock, rather than treating an unknown lock as ours.
    lock=tmp_path/'source_once_writer.lock'
    child=json.loads((tmp_path/'owned-child.json').read_text())
    assert child['pid']==process.pid or child['parent_pid']==process.pid
    assert lock.read_text()==str(child['pid'])
    lock.rename(tmp_path/'retained-owned-lock')
    ref=collections.publish_collection(work,proof,
        ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1),identity_bytes=4*1024**2)
    assert (work/'identity.sqlite').read_bytes()==before
    result=json.loads((work/'verification.json').read_text())['result']
    assert result['identity_rows']==65 and result['reused_partitions']==1
    assert len(list(collections.read_collection(ref,lambda:None)))==65
