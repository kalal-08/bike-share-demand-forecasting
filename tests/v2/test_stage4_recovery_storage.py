"""Synthetic check for checkpoint-driven reuse of replaced table blocks."""

import duckdb
import pytest
from types import SimpleNamespace


class Guard:
    def check(self):
        pass

    def reserve(self, name, amount):
        assert name == 'derived_rows' and amount > 0


def test_checkpoint_reuses_storage_after_replacements(tmp_path):
    path = tmp_path / 'samples.duckdb'
    with duckdb.connect(str(path)) as db:
        db.execute('CREATE TABLE sample AS SELECT i, i * 7 AS value FROM range(200000) t(i)')
        db.execute('CHECKPOINT')
        sizes = []
        for _ in range(20):
            db.execute('BEGIN')
            db.execute('CREATE OR REPLACE TABLE sample AS SELECT * FROM sample')
            db.execute('COMMIT')
            db.execute('CHECKPOINT')
            sizes.append(path.stat().st_size)
        assert db.execute('SELECT count(*), sum(value) FROM sample').fetchone() == (200000, 139999300000)
        assert max(sizes) < 2 * 1024 * 1024


def test_copy_committed_state_preserves_duplicates_and_source(tmp_path):
    from src.v2.modeling.recovery_storage import copy_committed_samples

    source, target = tmp_path / 'old.duckdb', tmp_path / 'new.duckdb'
    with duckdb.connect(str(source)) as db:
        db.execute('CREATE TABLE completed_members(member VARCHAR PRIMARY KEY, "scope" VARCHAR, receipt VARCHAR)')
        db.execute("INSERT INTO completed_members VALUES ('part_0000', 'scope', 'receipt')")
        db.execute('CREATE TABLE samples AS SELECT * FROM (VALUES (1, NULL), (1, NULL), (2, 3)) t(k, v)')
    before = source.read_bytes()
    assert copy_committed_samples(source, target, Guard()) == ['completed_members', 'samples']
    assert source.read_bytes() == before
    with duckdb.connect(str(target), read_only=True) as db:
        assert db.execute('SELECT count(*) FROM samples').fetchone()[0] == 3
        assert db.execute("SELECT constraint_type FROM duckdb_constraints() WHERE table_name='completed_members' AND constraint_type='PRIMARY KEY'").fetchone()[0] == 'PRIMARY KEY'
    with pytest.raises(ValueError, match='new target'):
        copy_committed_samples(source, target, Guard())


def test_copy_fails_closed_when_checkpoint_constraint_differs(tmp_path):
    from src.v2.modeling.recovery_storage import copy_committed_samples

    source, target = tmp_path / 'old.duckdb', tmp_path / 'new.duckdb'
    with duckdb.connect(str(source)) as db:
        db.execute('CREATE TABLE completed_members(member VARCHAR, "scope" VARCHAR, receipt VARCHAR)')
    with pytest.raises(ValueError, match='schema mismatch'):
        copy_committed_samples(source, target, Guard())


def test_replay_detects_changed_values(tmp_path):
    from src.v2.modeling.recovery_storage import copy_committed_samples, verify_replayed_samples

    source, target = tmp_path / 'old.duckdb', tmp_path / 'new.duckdb'
    with duckdb.connect(str(source)) as db:
        db.execute('CREATE TABLE completed_members(member VARCHAR PRIMARY KEY, "scope" VARCHAR, receipt VARCHAR)')
        db.execute('CREATE TABLE samples AS SELECT 1 AS value')
    copy_committed_samples(source, target, Guard())
    assert verify_replayed_samples(source, target, Guard()) == ['completed_members', 'samples']
    with duckdb.connect(str(target)) as db:
        db.execute('UPDATE samples SET value=2')
    with pytest.raises(ValueError, match='row mismatch'):
        verify_replayed_samples(source, target, Guard())


def test_copy_refuses_before_creating_output_when_guard_stops(tmp_path):
    from src.v2.modeling.recovery_storage import copy_committed_samples

    source, target = tmp_path / 'old.duckdb', tmp_path / 'new.duckdb'
    with duckdb.connect(str(source)):
        pass
    class Stopped:
        def check(self):
            raise RuntimeError('resource limit')
    with pytest.raises(RuntimeError, match='resource limit'):
        copy_committed_samples(source, target, Stopped())
    assert not target.exists()


def test_replay_refuses_unexpected_prefix_before_reading(tmp_path):
    from src.v2.modeling.recovery_replay import replay_committed_prefix

    guard = SimpleNamespace(auth={'members': ['part_0000']}, path=tmp_path)
    with pytest.raises(ValueError, match='unexpected approved development prefix'):
        replay_committed_prefix(guard, tmp_path)
