import json

import pytest

from scripts import stage3_collection
from src.v2.data.collections import _pin


def test_collection_reader_pins_proofs_and_uses_member_reader(tmp_path, monkeypatch):
    class Budget:
        state = {'authorization_sha256': 'grant'}

        def reserve(self, name, value):
            assert name == 'hash_bytes' and value > 0

        def check_time(self):
            pass

    def pin(path):
        return _pin(path, lambda: None)

    validation = tmp_path / 'validation.json'
    metrics = tmp_path / 'metrics.json'
    validation.write_text('{}')
    metrics.write_text('{}')
    (tmp_path / 'part_0000').mkdir()
    manifest = tmp_path / 'collection.json'
    manifest.write_text(json.dumps(dict(status='PASS_RESEARCH_SCOPE', authorization_sha256='grant',
        validation=pin(validation), metrics=pin(metrics), members={'part_0000': {'output': {'x': 1}}})))
    ref = pin(manifest)
    monkeypatch.setattr(stage3_collection, 'PartitionGuard', lambda root, budget: root)
    monkeypatch.setattr(stage3_collection, 'read_result', lambda root, ref, guard, name: iter([(root.name, name)]))
    assert list(stage3_collection.read_collection(tmp_path, ref, Budget(), 'features.parquet')) == [('part_0000', 'features.parquet')]
    metrics.write_text('{"changed":true}')
    with pytest.raises(ValueError, match='proof authentication'):
        list(stage3_collection.read_collection(tmp_path, ref, Budget(), 'features.parquet'))
