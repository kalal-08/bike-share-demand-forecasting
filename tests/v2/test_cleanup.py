"""Exact-file cleanup must refuse uncertainty before causing a side effect."""

import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest


def candidate(path):
    info = path.stat()
    return dict(path=str(path), classification='SAFE_DISPOSABLE',
        ownership_verified=True, dependency_checked=True, preservation_required=False,
        dependencies=[], identity=[info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns],
        sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def run_delete(root, row, journal, **kwargs):
    from scripts.stage1_cleanup import delete_exact
    return delete_exact(root, row, journal, idle=kwargs.get('idle', lambda: True))


@pytest.mark.skipif(os.name != 'nt', reason='Windows handle-confined deletion')
def test_cleanup_deletes_only_the_approved_file_and_is_idempotent(tmp_path):
    target = tmp_path/'fixture.bin'; target.write_bytes(b'fixture')
    protected = tmp_path/'accounting.json'; protected.write_text('{"rows":17}')
    row = candidate(target); journal = tmp_path/'deletions.jsonl'
    assert run_delete(tmp_path, row, journal)['deleted_bytes'] == 7
    assert not target.exists() and protected.read_text() == '{"rows":17}'
    assert run_delete(tmp_path, row, journal)['deleted_bytes'] == 0
    events = [json.loads(line) for line in journal.read_text().splitlines()]
    assert [e['status'] for e in events] == ['DELETE_INTENT', 'DELETED', 'ABSENT_NO_ACTION']


@pytest.mark.parametrize('field,value', [
    ('classification','KEEP_REQUIRED'), ('ownership_verified',False),
    ('dependency_checked',False), ('preservation_required',True),
    ('dependencies',['accepted/manifest.json']),
])
def test_cleanup_refuses_references_unknown_ownership_and_preservation(tmp_path,field,value):
    target=tmp_path/'fixture.bin'; target.write_bytes(b'fixture')
    row=candidate(target); row[field]=value
    with pytest.raises(ValueError): run_delete(tmp_path,row,tmp_path/'receipt.jsonl')
    assert target.read_bytes()==b'fixture'


def test_cleanup_refuses_active_workers(tmp_path):
    target=tmp_path/'fixture.bin'; target.write_bytes(b'fixture')
    with pytest.raises(ValueError,match='worker'):
        run_delete(tmp_path,candidate(target),tmp_path/'receipt.jsonl',idle=lambda:False)
    assert target.exists()


def test_cleanup_refuses_changed_file_identity(tmp_path):
    target=tmp_path/'fixture.bin'; target.write_bytes(b'fixture'); row=candidate(target)
    target.write_bytes(b'replaced and longer')
    with pytest.raises(ValueError,match='identity'):
        run_delete(tmp_path,row,tmp_path/'receipt.jsonl')
    assert target.read_bytes()==b'replaced and longer'


def test_cleanup_refuses_directory_and_boundary_escape(tmp_path):
    root=tmp_path/'root'; root.mkdir(); outside=tmp_path/'outside.bin'; outside.write_bytes(b'fixture')
    with pytest.raises(ValueError,match='boundary'):
        run_delete(root,candidate(outside),root/'receipt.jsonl')
    with pytest.raises(ValueError):
        run_delete(root,dict(candidate(outside),path=str(root)),root/'receipt.jsonl')
    assert outside.exists() and root.is_dir()


@pytest.mark.skipif(os.name != 'nt', reason='Windows junction confinement')
def test_cleanup_refuses_junction_and_preserves_target(tmp_path):
    root=tmp_path/'root'; root.mkdir(); outside=tmp_path/'outside'; outside.mkdir()
    target=outside/'fixture.bin'; target.write_bytes(b'fixture'); link=root/'link'
    subprocess.run(['cmd','/c','mklink','/J',str(link),str(outside)],check=True,capture_output=True)
    row=candidate(link/'fixture.bin')
    with pytest.raises(ValueError,match='reparse|boundary'):
        run_delete(root,row,root/'receipt.jsonl')
    assert target.exists()


@pytest.mark.skipif(os.name != 'nt', reason='Windows sharing and handle identity')
def test_cleanup_refuses_an_open_file(tmp_path):
    target=tmp_path/'fixture.bin'; target.write_bytes(b'fixture'); row=candidate(target)
    with target.open('rb'):
        with pytest.raises(OSError):run_delete(tmp_path,row,tmp_path/'receipt.jsonl')
    assert target.exists()


def test_cleanup_refuses_when_intent_cannot_be_persisted(tmp_path):
    target=tmp_path/'fixture.bin'; target.write_bytes(b'fixture')
    with pytest.raises(OSError):
        run_delete(tmp_path,candidate(target),tmp_path/'missing/receipt.jsonl')
    assert target.exists()


@pytest.mark.skipif(os.name != 'nt', reason='Windows deletion with partial-batch failure')
def test_cleanup_partial_failure_does_not_delete_the_remaining_file(tmp_path):
    first=tmp_path/'a.bin'; first.write_bytes(b'abc')
    second=tmp_path/'b.bin'; second.write_bytes(b'xyz'); row=candidate(second)
    assert run_delete(tmp_path,candidate(first),tmp_path/'receipt.jsonl')['deleted_bytes']==3
    second.write_bytes(b'changed')
    with pytest.raises(ValueError):run_delete(tmp_path,row,tmp_path/'receipt.jsonl')
    assert not first.exists() and second.read_bytes()==b'changed'
