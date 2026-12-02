"""Final reporting must reject receipt drift even when aggregate counts agree."""

import hashlib
from types import SimpleNamespace

import pytest
import psutil

from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1_closeout import load


@pytest.mark.parametrize('name,before,after', [
    ('reconciliation.json', {'outcomes': {'CANONICAL': 2, 'QUARANTINED': 1}},
     {'outcomes': {'CANONICAL': 1, 'QUARANTINED': 2}}),
    ('source_proof.json', {'member_sha256': 'a'*64}, {'member_sha256': 'b'*64}),
    ('official-metadata.json', {'url': 'https://official.example/source'}, {'url': 'https://other.example/source'}),
    ('cleanup_result.json', {'deleted_bytes': 0}, {'deleted_bytes': 1}),
])
def test_final_reporting_authenticates_pinned_receipts(tmp_path, name, before, after):
    path = tmp_path/name
    save_json(path, before)
    expected = dict(path=str(path.resolve()), bytes=path.stat().st_size,
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    assert load(path, expected) == before
    save_json(path, after)
    with pytest.raises(ValueError, match='pinned receipt'):
        load(path, expected)


@pytest.mark.parametrize('foreign', [False, True])
def test_closeout_ignores_own_launcher_but_blocks_foreign_worker(monkeypatch, foreign):
    from scripts import stage1_batch1_closeout as closeout
    parent = psutil.Process().ppid()
    process = SimpleNamespace(pid=-1 if foreign else parent,
        info={'cmdline': ['python', '-m', 'scripts.stage1_batch1_closeout']})
    monkeypatch.setattr(closeout.psutil, 'process_iter', lambda fields: [process])
    class ReachedInput(Exception):
        pass
    def stop_at_input(path):
        raise ReachedInput()
    monkeypatch.setattr(closeout, 'load', stop_at_input)
    if foreign:
        with pytest.raises(ValueError, match='worker remains active'):
            closeout.run()
    else:
        with pytest.raises(ReachedInput):
            closeout.run()
