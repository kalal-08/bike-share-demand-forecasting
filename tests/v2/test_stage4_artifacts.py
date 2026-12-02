import json
from pathlib import Path
import subprocess
import sys
import time

import pytest

from test_stage4_consumer import setup_collection


def test_bundle_is_immutable_cacheable_and_authenticates_outputs(tmp_path):
    from src.v2.modeling.consumer import ConsumerGuard
    from src.v2.modeling.artifacts import publish_bundle, read_bundle
    _, consumer, _=setup_collection(tmp_path)
    (consumer/'model.json').write_text('{"synthetic":true}')
    guard=ConsumerGuard(consumer); outputs={'model.json':consumer/'model.json'}
    ref=publish_bundle(guard,'v1',outputs,{'source':'fixture','policy':'one'})
    assert read_bundle(guard,ref)['lineage']=={'source':'fixture','policy':'one'}
    before=dict(guard.budget['counters'])
    assert publish_bundle(guard,'v1',outputs,{'source':'fixture','policy':'one'})==ref
    assert guard.budget['counters'].get('input_rows',0)==before.get('input_rows',0)==0
    with pytest.raises(ValueError, match='immutable'):
        publish_bundle(guard,'v1',outputs,{'source':'fixture','policy':'two'})
    (consumer/'model.json').write_text('tampered')
    with pytest.raises(ValueError, match='authentication'):
        read_bundle(guard,ref)


def test_unknown_publication_lock_is_never_removed(tmp_path):
    from src.v2.modeling.consumer import ConsumerGuard
    from src.v2.modeling.artifacts import publish_bundle, recover_bundle_lock
    _, consumer, _=setup_collection(tmp_path)
    version=consumer/'v1';version.mkdir();lock=version/'writer.lock';lock.write_text('{}')
    (consumer/'model.json').write_text('{}')
    guard=ConsumerGuard(consumer)
    with pytest.raises(FileExistsError): publish_bundle(guard,'v1',{'model.json':consumer/'model.json'},{'source':'fixture'})
    with pytest.raises(ValueError): recover_bundle_lock(guard,'v1')
    assert lock.read_text()=='{}'


def test_abrupt_manifest_exit_recovers_checkpoint_without_refunds(tmp_path):
    from src.v2.modeling.consumer import ConsumerGuard
    from src.v2.modeling.artifacts import publish_bundle, read_bundle, recover_bundle_lock
    _, consumer, _=setup_collection(tmp_path)
    (consumer/'model.json').write_text('{"synthetic":true}')
    program=f'''
import os
from pathlib import Path
from src.v2.modeling.consumer import ConsumerGuard
from src.v2.modeling import artifacts
root=Path({str(consumer)!r})
original=artifacts.save_json
def crash(path, value, **kwargs):
    original(path,value,**kwargs)
    if path.name=='manifest.json': os._exit(86)
artifacts.save_json=crash
artifacts.publish_bundle(ConsumerGuard(root),'v1',{{'model.json':root/'model.json'}},{{'source':'fixture'}})
'''
    assert subprocess.run([sys.executable,'-B','-c',program],timeout=30).returncode==86
    guard=ConsumerGuard(consumer)
    before=dict(guard.budget['counters'])
    assert (consumer/'v1/writer.lock').exists() and 'v1' not in guard.budget['accepted_versions']
    recover_bundle_lock(guard,'v1')
    ref=publish_bundle(guard,'v1',{'model.json':consumer/'model.json'},{'source':'fixture'})
    assert read_bundle(guard,ref)['status']=='ACCEPTED_ARTIFACTS_NOT_STAGE4_PASS'
    assert all(guard.budget['counters'][k]>=v for k,v in before.items())


def test_bundle_consumer_does_not_reopen_producer_authority(tmp_path):
    from scripts.stage0_snapshot import save_json
    from src.v2.modeling.consumer import ConsumerGuard
    from src.v2.modeling.artifacts import publish_bundle, read_bundle
    _, producer, grant=setup_collection(tmp_path)
    (producer/'model.json').write_text('{}')
    ref=publish_bundle(ConsumerGuard(producer),'v1',{'model.json':producer/'model.json'},{'source':'fixture'})
    reader=tmp_path/'bundle_reader'; reader.mkdir()
    grant.update(input_root=str(producer),bundle=ref,created_epoch=time.time())
    save_json(reader/'authorization.json',grant)
    before=(producer/'budget.json').read_bytes()
    assert read_bundle(ConsumerGuard(reader),ref,producer_root=producer)['lineage']=={'source':'fixture'}
    assert (producer/'budget.json').read_bytes()==before
