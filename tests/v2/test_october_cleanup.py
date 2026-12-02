"""Only prospectively registered disposable files can enter October's cleanup."""

import json
import time

import pytest


def test_cleanup_plan_keeps_dependencies_and_unregistered_evidence(tmp_path):
    from scripts.stage1_october_cleanup import plan_files
    scratch=tmp_path/'scratch';scratch.mkdir()
    disposable=scratch/'spill.tmp';disposable.write_bytes(b'spill')
    dependency=scratch/'required.parquet';dependency.write_bytes(b'data')
    evidence=scratch/'accounting.json';evidence.write_text('{}')
    outside=tmp_path/'outside.tmp';outside.write_bytes(b'keep')
    registration=dict(namespaces=[dict(path='scratch',kind='SYNTHETIC_TEST_BULK',allowed_extensions=['.tmp','.parquet'])])
    rows=plan_files(tmp_path,registration,{dependency.resolve()},0,lambda:None)
    assert {r['path'] for r in rows}=={str(disposable.resolve())}
    assert disposable.read_bytes()==b'spill' and dependency.exists() and evidence.exists() and outside.exists()


def test_cleanup_plan_refuses_preexisting_or_escaped_namespace(tmp_path):
    from scripts.stage1_october_cleanup import plan_files
    scratch=tmp_path/'scratch';scratch.mkdir();(scratch/'old.tmp').write_bytes(b'keep')
    registration=dict(namespaces=[dict(path='scratch',kind='DUCKDB_SPILL',allowed_extensions=['.tmp'])])
    with pytest.raises(ValueError,match='predates registration'):
        plan_files(tmp_path,registration,set(),time.time_ns()+10**9,lambda:None)
    registration['namespaces'][0]['path']='../outside'
    with pytest.raises(ValueError,match='boundary'):
        plan_files(tmp_path,registration,set(),0,lambda:None)


@pytest.mark.skipif(__import__('os').name!='nt',reason='Windows junction exclusion')
def test_cleanup_plan_does_not_follow_nested_fixture_junction(tmp_path):
    import subprocess
    from scripts.stage1_october_cleanup import plan_files
    scratch=tmp_path/'scratch';scratch.mkdir();good=scratch/'good.tmp';good.write_bytes(b'owned')
    outside=tmp_path/'outside';outside.mkdir();protected=outside/'keep.tmp';protected.write_bytes(b'keep')
    subprocess.run(['cmd','/c','mklink','/J',str(scratch/'link'),str(outside)],check=True,capture_output=True)
    registration=dict(namespaces=[dict(path='scratch',kind='DUCKDB_SPILL',allowed_extensions=['.tmp'])])
    rows=plan_files(tmp_path,registration,set(),0,lambda:None)
    assert [r['path'] for r in rows]==[str(good.resolve())]
    assert protected.read_bytes()==b'keep'


def test_source_cache_probe_uses_complete_proof_without_reserving_rows(tmp_path,archive_factory,trip):
    from scripts.stage1_october_cleanup import verify_source_cache
    from scripts.stage0_snapshot import ResourceGuard,save_json
    from src.v2.contracts.archive import ArchiveSpec,Limits
    from src.v2.data.fresh import parse_source
    work=tmp_path/'fresh';work.mkdir()
    value=archive_factory([('a.csv',[trip])]);spec=ArchiveSpec.from_dict(value)
    guard=ResourceGuard(tmp_path,max_disk=3*1024**3,min_free=1)
    proof=parse_source(work,spec,Limits(),guard,lambda n:None,first=7)
    save_json(work/'archive_spec.json',value)
    assert verify_source_cache(work,guard)==proof


def test_cleanup_help_and_missing_execute_flag_cannot_start_deletion(monkeypatch):
    from scripts import stage1_october_cleanup
    monkeypatch.setattr(stage1_october_cleanup,'execute',lambda:pytest.fail('CLI started deletion'))
    with pytest.raises(SystemExit) as help_exit:
        stage1_october_cleanup.main(['--help'])
    assert help_exit.value.code==0
    with pytest.raises(SystemExit) as missing_flag:
        stage1_october_cleanup.main([])
    assert missing_flag.value.code==2


def test_scope_directories_are_not_inputs_but_required_paths_stay_protected(tmp_path):
    from scripts.stage1_october_cleanup import collect_dependencies
    required=tmp_path/'required.parquet';required.write_bytes(b'data')
    recovery=tmp_path/'recovery';recovery.mkdir()
    metadata=dict(root=str(tmp_path),roots=[str(tmp_path)],work=str(tmp_path),namespaces=[str(tmp_path)],
        canonical_inputs=[dict(path=str(required))],required_checkpoint_directory=str(recovery))
    assert collect_dependencies(metadata,tmp_path)=={required.resolve(),recovery.resolve()}
