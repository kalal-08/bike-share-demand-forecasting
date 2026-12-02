import copy
import json

import pytest

from src.v2.operations import artifacts
from src.v2.operations.events import admit_trips
from test_simulation import scenario,canonical_trips,SOURCE


def inputs():
    s=scenario();return s,admit_trips(s,canonical_trips(),SOURCE)


def test_publish_and_cache_reuse_without_replay(tmp_path,monkeypatch):
    s,a=inputs();first=artifacts.run_scenario(tmp_path,'v1',s,a)
    assert first['manifest']['sha256'] and not first['cache_hit']
    monkeypatch.setattr(artifacts,'replay',lambda *a,**k:pytest.fail('cache replayed completed events'))
    cached=artifacts.run_scenario(tmp_path,'v1',s,a)
    assert cached['cache_hit'] and cached['result']==first['result']
    assert artifacts.read_result(tmp_path/'v1')['validation']['events_checked']==6


def test_policy_or_source_changes_cannot_overwrite_accepted_run(tmp_path,monkeypatch):
    from src.v2.contracts.scenario import ReplaySource
    s,a=inputs();artifacts.run_scenario(tmp_path,'v1',s,a)
    before=(tmp_path/'v1/manifest.json').read_bytes()
    changed=admit_trips(s,canonical_trips(),ReplaySource('c'*64,'d'*64))
    with pytest.raises(ValueError,match='immutable'):artifacts.run_scenario(tmp_path,'v1',s,changed)
    monkeypatch.setattr(artifacts,'implementation_hash',lambda:'changed')
    with pytest.raises(ValueError,match='immutable'):artifacts.run_scenario(tmp_path,'v1',s,a)
    assert (tmp_path/'v1/manifest.json').read_bytes()==before
    assert artifacts.read_result(tmp_path/'v1')['result']['final_stock']=={'A':1,'B':1}


def test_interrupted_publication_recovers_retained_result_without_replay(tmp_path,monkeypatch):
    s,a=inputs();original=artifacts.save_json
    def fail(path,value,*args,**kwargs):
        if path.name=='validation.json':raise OSError('fixture interruption before acceptance')
        return original(path,value,*args,**kwargs)
    monkeypatch.setattr(artifacts,'save_json',fail)
    with pytest.raises(OSError):artifacts.run_scenario(tmp_path,'v1',s,a)
    assert (tmp_path/'v1/descriptor.json').exists() and not (tmp_path/'v1/manifest.json').exists()
    with pytest.raises(ValueError):artifacts.read_result(tmp_path/'v1')
    monkeypatch.setattr(artifacts,'save_json',original)
    monkeypatch.setattr(artifacts,'replay',lambda *a,**k:pytest.fail('retained candidate was rebuilt'))
    recovered=artifacts.run_scenario(tmp_path,'v1',s,a)
    assert recovered['result']['final_stock']=={'A':1,'B':1}


def test_tampering_and_unknown_or_live_writer_fail_closed(tmp_path):
    import os,psutil
    s,a=inputs();artifacts.run_scenario(tmp_path,'v1',s,a)
    lease=tmp_path/'v1/writer.lock'
    lease.write_text(json.dumps(dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=artifacts.input_key(s,a))))
    with pytest.raises(ValueError):artifacts.read_result(tmp_path/'v1')
    with pytest.raises(ValueError,match='live'):artifacts.recover_dead_writer(tmp_path/'v1',s,a)
    lease.write_text(json.dumps(dict(pid=123456789,created=1.,input_key='unknown')))
    with pytest.raises(ValueError,match='unknown'):artifacts.recover_dead_writer(tmp_path/'v1',s,a)
    assert lease.exists()


def test_changed_output_and_path_escape_rejected(tmp_path):
    s,a=inputs();artifacts.run_scenario(tmp_path,'v1',s,a)
    p=tmp_path/'v1/result.json';data=json.loads(p.read_text());data['final_stock']['A']=100;p.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='hash'):artifacts.read_result(tmp_path/'v1')
    with pytest.raises(ValueError):artifacts.run_scenario(tmp_path,'../escape',s,a)


def test_reparse_root_refused_before_resolving_away_evidence(tmp_path,monkeypatch):
    from pathlib import Path
    s,a=inputs();original=Path.is_junction
    monkeypatch.setattr(Path,'is_junction',lambda p:p==tmp_path or original(p))
    with pytest.raises(ValueError,match='reparse'):artifacts.run_scenario(tmp_path,'v1',s,a)
