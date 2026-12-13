import pytest
from src.v2.operations.catalog import node_metrics, read_selection


def test_node_metrics_preserves_suppressed_return_denominator_and_quiet_node():
    rows=[dict(node='A',kind='DEPARTURE',outcome='DEPARTURE_REJECTED_EMPTY'),
          dict(node='B',kind='RETURN',outcome='RETURN_SUPPRESSED'),
          dict(node='A',kind='RETURN',outcome='EXTERNAL_RETURN_REJECTED_FULL')]
    result=node_metrics(['A','B','C'],rows)
    assert result['A']['offered_departures']==1
    assert result['A']['rejected_departures']==1
    assert result['A']['full_dock_returns']==1
    assert result['B']['offered_returns']==1
    assert result['B']['attempted_returns']==0
    assert result['B']['full_dock_return_rate'] is None
    assert result['C']['offered_events']==0
    assert result['C']['rental_rejection_rate'] is None


def test_unknown_event_outcome_fails_closed():
    with pytest.raises(ValueError,match='outcome'):
        node_metrics(['A'],[dict(node='A',kind='RETURN',outcome='NEW_UNSUPPORTED_RULE')])


def test_catalog_reader_rejects_unaccepted_catalog(tmp_path):
    import json,hashlib
    path=tmp_path/'manifest.json';path.write_text(json.dumps(dict(status='CANDIDATE')))
    ref=dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
    with pytest.raises(ValueError,match='accepted'):
        read_selection(ref,tmp_path,'unknown','NO_MOVE')


def test_stage6_cleanup_limits_ownership_and_preserves_dependencies(tmp_path):
    from src.v2.operations.retention import cleanup_plan
    root=tmp_path/'stage6';scratch=root/'batch1_synthetic_v1/tests/test_retention'
    scratch.mkdir(parents=True);(scratch/'disposable.txt').write_text('scratch')
    keep=root/'batch1_synthetic_v1/tests/test_keep';keep.mkdir();anchor=keep/'proof.json';anchor.write_text('{}')
    accepted=root/'batch3_grid_v1';accepted.mkdir();(accepted/'manifest.json').write_text('{}')
    plan=cleanup_plan(root,set())
    assert {f['path'] for f in plan['files']}=={str(scratch/'disposable.txt'),str(anchor)}
    assert anchor.exists() and (accepted/'manifest.json').exists()
    assert plan['bytes']==9
    assert cleanup_plan(root,{anchor})['files']==[]


def test_normal_reader_exposes_population_denominators_and_rejects_tampering(tmp_path):
    import json
    from src.v2.operations.artifacts import pin
    def write(name,value):
        path=tmp_path/name;path.write_text(json.dumps(value));return pin(path)
    case=dict(scenario=dict(scenario_id='fixed'),policies={n:dict(summary=dict(rejected_departures=2)) for n in ('NO_MOVE','HEURISTIC','OPTIMIZED')},
        forecast=[],source_scope=dict(data_scope='SOURCE_MONTH_SUBSET_V1'),geometry={},node_support={},
        admission=dict(ongoing_arrivals_excluded=3,denominator=100),planning_hash='a'*64,forecast_hash='b'*64,
        inventory='SYNTHETIC',transfer_abstraction='INSTANTANEOUS_NOT_TRUCK_ROUTING',rights='NOT_VERIFIED')
    case_ref=write('case.json',case);catalog=write('catalog.json',dict(cases=dict(fixed=case_ref)))
    configurations=write('configurations.json',dict(fixed=dict(move_budget=5,solver_version='pinned-native-version')))
    manifest=write('manifest.json',dict(status='STAGE6_PASS_RESEARCH_SCOPE',catalog=catalog,
        schema_version='STAGE6_ANALYTICAL_V1',configurations=configurations))
    result=read_selection(manifest,tmp_path,'fixed','NO_MOVE')
    assert result['admission']==dict(ongoing_arrivals_excluded=3,denominator=100)
    assert result['planning_hash']=='a'*64 and result['inventory']=='SYNTHETIC'
    assert result['summary']['rejected_departures']==2
    assert result['configuration']['move_budget']==5
    with pytest.raises(ValueError,match='unsupported'):read_selection(manifest,tmp_path,'other','NO_MOVE')
    (tmp_path/'case.json').write_text('{}')
    with pytest.raises(ValueError,match='hash'):read_selection(manifest,tmp_path,'fixed','NO_MOVE')


def test_authentication_anchor_does_not_pin_mutable_checkpoint(tmp_path):
    import json,hashlib
    from scripts.stage6_closeout import freeze_authentication_anchor
    live=tmp_path/'authentication_checkpoint.json';live.write_text('{}')
    class Meter:
        def reserve(self,*args):pass
        def check(self):pass
    ref=freeze_authentication_anchor(tmp_path,Meter())
    anchor=json.loads(__import__('pathlib').Path(ref['path']).read_text())
    live.write_text('{"later":"authentication"}')
    frozen=__import__('pathlib').Path(anchor['checkpoint']['path'])
    assert frozen!=live and frozen.read_text()=='{}'
    assert hashlib.sha256(frozen.read_bytes()).hexdigest()==anchor['checkpoint']['sha256']
    with pytest.raises(ValueError,match='immutable'):freeze_authentication_anchor(tmp_path,Meter())
