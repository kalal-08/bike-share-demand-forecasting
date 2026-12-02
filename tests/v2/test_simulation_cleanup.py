from pathlib import Path
import pytest
from src.v2.operations.retention import cleanup_plan


def test_only_owned_synthetic_test_scratch_can_be_removed(tmp_path):
    root=tmp_path/'stage5';scratch=root/'batch2_february_v1/test_red';scratch.mkdir(parents=True)
    (scratch/'toy.json').write_text('{}')
    cache=root/'batch2_february_v1/event_cache';cache.mkdir();(cache/'keep.json').write_text('{}')
    unknown=root/'unrelated/test_red';unknown.mkdir(parents=True);(unknown/'keep').write_text('x')
    plan=cleanup_plan(root,set())
    assert [Path(p['path']).name for p in plan['files']]==['toy.json']
    assert plan['bytes']==2 and plan['files'][0]['sha256']
    assert cleanup_plan(root,{(scratch/'toy.json').resolve()})['files']==[]


def test_junction_and_wrong_root_fail_closed(tmp_path,monkeypatch):
    with pytest.raises(ValueError):cleanup_plan(tmp_path,set())
    root=tmp_path/'stage5';scratch=root/'batch3_cached_v1/test_x';scratch.mkdir(parents=True)
    (scratch/'toy').write_text('x');original=Path.is_junction
    monkeypatch.setattr(Path,'is_junction',lambda p:p==scratch or original(p))
    plan=cleanup_plan(root,set())
    assert plan['files']==[] and plan['retained'][0]['reason'].startswith('unsafe fixture retained')


def test_linked_child_is_not_followed_but_regular_scratch_is_eligible(tmp_path,monkeypatch):
    root=tmp_path/'stage5';scratch=root/'batch3_cached_v1/test_x';linked=scratch/'linked';linked.mkdir(parents=True)
    (linked/'keep').write_text('protected');(scratch/'remove').write_text('toy')
    original=Path.is_junction
    monkeypatch.setattr(Path,'is_junction',lambda p:p==linked or original(p))
    plan=cleanup_plan(root,set())
    assert [Path(f['path']).name for f in plan['files']]==['remove']
    assert plan['retained'][0]['path']==str(linked)
