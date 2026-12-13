import hashlib
import json
import time

import pytest

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _pin
from src.v2.forecasting.artifacts import publish
from test_forecast_origin import fixture
from test_stage3_artifacts import authorization, contract


def setup_collection(tmp_path):
    producer = tmp_path / 'producer'
    producer.mkdir()
    part = producer / 'part_0000'
    guard = authorization(part)
    with fixture() as db:
        member = publish(db, part, 'accepted', contract(), guard)
    # Expired producer authority must not invalidate immutable accepted outputs.
    (producer / 'authorization.json').write_text(json.dumps({'created_epoch': 0}))
    pin = lambda p: _pin(p, lambda: None)
    for name, value in [('validation.json', {'status': 'PASS_RESEARCH_SCOPE'}), ('metrics.json', {})]:
        save_json(producer / name, value)
    collection = dict(status='PASS_RESEARCH_SCOPE', authorization_sha256=hashlib.sha256((producer/'authorization.json').read_bytes()).hexdigest(),
        contract_hash='frozen', validation=pin(producer/'validation.json'), metrics=pin(producer/'metrics.json'),
        members={'part_0000': {'output': member}})
    save_json(producer / 'accepted_collection.json', collection)
    consumer = tmp_path / 'consumer'
    consumer.mkdir()
    grant = dict(stage=4, status='OWNER_APPROVED', scope='SYNTHETIC_FIXTURE_ONLY', created_epoch=time.time(),
        approval_reference='synthetic implementation authorization', input_root=str(producer),
        collection=pin(producer/'accepted_collection.json'), members=['part_0000'], limits=dict(guard.limits))
    save_json(consumer/'authorization.json', grant)
    return producer, consumer, grant


def test_consumer_reads_expired_producer_without_mutating_it(tmp_path):
    from src.v2.modeling.consumer import ConsumerGuard, read_collection
    producer, consumer, grant = setup_collection(tmp_path)
    before = {str(p): p.read_bytes() for p in producer.rglob('*') if p.is_file()}
    guard = ConsumerGuard(consumer)
    assert sum(b.num_rows for b in read_collection(guard, 'features.parquet')) == 4
    assert {str(p): p.read_bytes() for p in producer.rglob('*') if p.is_file()} == before
    charged = dict(guard.budget['counters'])
    assert charged['derived_rows'] == 4 and charged['hash_bytes'] > 0
    assert charged['input_rows'] == 4 and charged['input_bytes'] > 0
    assert ConsumerGuard(consumer).budget['counters'] == charged


def test_expired_consumer_refused_before_consumption(tmp_path):
    from src.v2.modeling.consumer import ConsumerGuard
    _, consumer, grant = setup_collection(tmp_path)
    grant['created_epoch'] = 0
    save_json(consumer/'authorization.json', grant)
    with pytest.raises(RuntimeError, match='expired'):
        ConsumerGuard(consumer)


def test_repeated_reads_keep_resource_monitor_active(tmp_path):
    from src.v2.modeling.consumer import ConsumerGuard, read_collection
    _, consumer, _ = setup_collection(tmp_path)
    guard = ConsumerGuard(consumer)
    list(read_collection(guard, 'features.parquet'))
    second = read_collection(guard, 'features.parquet')
    try:
        next(second)
        assert guard.thread.is_alive() and not guard.stopped.is_set()
    finally:
        second.close()


def test_reader_does_not_stop_callers_monitor(tmp_path):
    from src.v2.modeling.consumer import ConsumerGuard, read_collection
    _, consumer, _ = setup_collection(tmp_path)
    guard = ConsumerGuard(consumer)
    guard.start()
    try:
        list(read_collection(guard, 'features.parquet'))
        assert guard.thread.is_alive() and not guard.stopped.is_set()
    finally:
        guard.stop()


@pytest.mark.parametrize('failure', ['tampered', 'unaccepted', 'locked', 'budget', 'membership'])
def test_consumer_fails_closed(tmp_path, failure):
    from src.v2.modeling.consumer import ConsumerGuard, read_collection
    producer, consumer, grant = setup_collection(tmp_path)
    if failure == 'tampered':
        (producer/'part_0000/accepted/features.parquet').write_bytes(b'changed')
    elif failure == 'unaccepted':
        p = producer/'part_0000/budget.json'
        state = json.loads(p.read_text()); state['accepted_versions'] = {}; save_json(p, state)
    elif failure == 'locked':
        (consumer/'reader.lock').write_text('unknown owner')
    elif failure == 'membership':
        grant['members'] = ['absent']; save_json(consumer/'authorization.json', grant)
    else:
        grant['limits']['derived_rows'] = 3; save_json(consumer/'authorization.json', grant)
    with pytest.raises((ValueError, RuntimeError, FileExistsError)):
        list(read_collection(ConsumerGuard(consumer), 'features.parquet'))
