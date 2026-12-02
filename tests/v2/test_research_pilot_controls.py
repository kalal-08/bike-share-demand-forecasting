import json
import hashlib
import time
from pathlib import Path

import pytest

from scripts.stage0_snapshot import save_json
from scripts.stage2_research_pilot import PilotMeter, load_scan_checkpoint, input_metadata, main
from src.v2.data.collections import _pin
from src.v2.data.station_hour_artifacts import publish_station_hours, read_station_hours
from test_research_scope import aggregate,raw


def meter(work):
    limits=dict(runtime_seconds=60,max_rss_bytes=2*1024**3,max_disk_bytes=64*1024**2,
        min_free_bytes=0,min_available_ram_during=0,source_reserved_rows=3,
        identity_selects=1,identity_probes=2,hash_reserved_bytes=1024**2)
    save_json(work/'authorization.json',dict(start_epoch=time.time(),limits=limits))
    save_json(work/'budget.json',dict(authorization_sha256=hashlib.sha256((work/'authorization.json').read_bytes()).hexdigest(),
        status='TEST_ONLY',phase='synthetic',source_reserved_rows=0,source_decoded_rows=0,
        identity_selects=0,identity_probes=0,identity_rows_returned=0,hash_reserved_bytes=0,hash_completed_bytes=0))
    return PilotMeter(work)


def test_durable_row_query_and_hash_refusal(tmp_path):
    guard=meter(tmp_path)
    guard.reserve_source(2);guard.note_source_decoded(2)
    assert json.loads((tmp_path/'budget.json').read_text())['source_reserved_rows']==3
    with pytest.raises(RuntimeError,match='source row ceiling'):guard.reserve_source(2)
    guard.reserve_identity_query(2)
    with pytest.raises(RuntimeError,match='query/probe ceiling'):guard.reserve_identity_query(1)
    with pytest.raises(RuntimeError,match='hash_reserved_bytes'):guard.reserve('hash_reserved_bytes',2*1024**2)
    assert json.loads((tmp_path/'budget.json').read_text())['identity_probes']==2


def test_research_typed_publication_and_cache_without_source_reads(tmp_path,trip):
    guard=meter(tmp_path)
    result,ledger=aggregate([raw(trip,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')])
    quality=tmp_path/'ledger.json';save_json(quality,json.loads(json.dumps(ledger,default=lambda value:value.isoformat())))
    lineage=dict(pilot_selection_hash='a'*64,quality_ledger=guard.pin(quality),
        data_scope='SYNTHETIC_FIXTURE_ONLY',timestamp_policy='NY_WALL_PROVISIONAL_V1')
    ref=publish_station_hours(tmp_path,'research',result,lineage,guard)
    before=guard.budget['source_reserved_rows']
    assert publish_station_hours(tmp_path,'research',result,lineage,guard)==ref
    table=read_station_hours(tmp_path,ref,guard)
    assert str(table.schema.field('snapshot_recorded_endpoint_count').type)=='int64'
    assert table.column('completed_trip_count').null_count==table.num_rows
    assert guard.budget['source_reserved_rows']==before==0
    assert json.loads(Path(ref['path']).read_text())['target']=='SOURCE_SNAPSHOT_RECORDED_IDS_V1'


def test_checkpoint_requires_all_authenticated_outputs_and_unchanged_input(tmp_path):
    guard=meter(tmp_path);input_file=tmp_path/'fixture_input';input_file.write_bytes(b'input')
    result=dict(rows=[],target_definition_version='SOURCE_SNAPSHOT_RECORDED_IDS_V1')
    files=['result.json','quality_ledger.jsonl','scope.json','authenticated_chain.json','executed_code.json','eof_2026-04.json','eof_2026-05.json']
    for name in files:save_json(tmp_path/name,{})
    save_json(tmp_path/'result.json',result)
    save_json(tmp_path/'authenticated_chain.json',dict(input_metadata=input_metadata([dict(path=str(input_file))])))
    outputs={name:guard.pin(tmp_path/name) for name in files}
    descriptor=tmp_path/'complete_scan_descriptor.json';save_json(descriptor,dict(outputs=outputs))
    guard.budget['completed_scan_anchor']=guard.pin(descriptor);guard.persist()
    assert load_scan_checkpoint(tmp_path,guard)==result
    input_file.write_bytes(b'changed')
    with pytest.raises(ValueError,match='metadata changed'):load_scan_checkpoint(tmp_path,guard)
    save_json(descriptor,dict(outputs={}))
    guard.budget['completed_scan_anchor']=guard.pin(descriptor)
    with pytest.raises(ValueError,match='incomplete'):load_scan_checkpoint(tmp_path,guard)


def test_public_reads_require_pilot_acceptance_not_only_manifest(tmp_path,trip):
    guard=meter(tmp_path);guard.budget['status']='RUNNING_ONE_ATTEMPT';guard.persist()
    result,ledger=aggregate([raw(trip,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')])
    quality=tmp_path/'ledger.json';save_json(quality,json.loads(json.dumps(ledger,default=lambda value:value.isoformat())))
    lineage=dict(pilot_selection_hash='a'*64,quality_ledger=guard.pin(quality),
        data_scope='AUTHENTIC_PILOT',timestamp_policy='NY_WALL_PROVISIONAL_V1',
        pilot_gate=dict(path=str(tmp_path/'budget.json'),authorization_sha256=guard.budget['authorization_sha256']))
    ref=publish_station_hours(tmp_path,'pending',result,lineage,guard)
    with pytest.raises(ValueError,match='acceptance'):read_station_hours(tmp_path,ref,guard)
    assert publish_station_hours(tmp_path,'pending',result,lineage,guard)==ref
    save_json(tmp_path/'verification.json',dict(status='PASS_RESEARCH_PILOT_CHECKS',output=ref))
    receipt=guard.pin(tmp_path/'verification.json')
    guard.budget.update(status='PASS_RESEARCH_PILOT_ONLY',accepted_manifest_sha256=ref['sha256'],verification_receipt=receipt);guard.persist()
    assert read_station_hours(tmp_path,ref,guard).num_rows==8
    save_json(tmp_path/'resource_stop.json',dict(reason='fixture stop'))
    with pytest.raises(ValueError,match='acceptance'):read_station_hours(tmp_path,ref,guard)


def test_existing_launch_lock_blocks_before_meter_or_budget_write(tmp_path,monkeypatch):
    meter(tmp_path);(tmp_path/'pilot.lock').write_text('existing owner')
    original=(tmp_path/'budget.json').read_bytes()
    def forbidden(*args,**kwargs):raise AssertionError('mutable meter constructed before exclusive lock')
    monkeypatch.setattr('scripts.stage2_research_pilot.PilotMeter',forbidden)
    with pytest.raises(FileExistsError):main(tmp_path)
    assert (tmp_path/'budget.json').read_bytes()==original
