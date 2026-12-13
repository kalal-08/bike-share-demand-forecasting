"""Refuse unsafe phases before writes and retain descriptors across verification failure."""

import json

import pytest

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import ResourceGuard


def test_phase_reserves_spill_output_journal_and_buffers(tmp_path):
    from src.v2.data.verification import reserve_phase

    guard = ResourceGuard(tmp_path, max_disk=128 * 1024**2, min_free=1)
    reserve_phase(guard, spill_bytes=16 * 1024**2, output_bytes=16 * 1024**2,
                  journal_bytes=16 * 1024**2, buffer_bytes=16 * 1024**2)
    with pytest.raises(LimitExceeded, match="phase"):
        reserve_phase(guard, spill_bytes=64 * 1024**2, output_bytes=32 * 1024**2,
                      journal_bytes=16 * 1024**2, buffer_bytes=16 * 1024**2)
    assert list(tmp_path.iterdir()) == []


def test_exact_ordinal_checks_refuse_duplicates_and_out_of_range(tmp_path):
    import duckdb
    from src.v2.data.verification import check_ordinals

    db = duckdb.connect()
    try:
        db.execute('CREATE TABLE sample AS SELECT i AS record_index FROM range(1,12001) t(i)')
        check_ordinals(db, 'sample', 12000, lambda: None, complete=True, batch_size=1000)
        db.execute('UPDATE sample SET record_index=1000 WHERE record_index=999')
        with pytest.raises(ValueError, match="ordinal"):
            check_ordinals(db, 'sample', 12000, lambda: None, complete=True, batch_size=1000)
        db.execute('UPDATE sample SET record_index=12001 WHERE record_index=12000')
        with pytest.raises(ValueError, match="ordinal"):
            check_ordinals(db, 'sample', 12000, lambda: None, complete=True, batch_size=1000)
    finally:
        db.close()


def test_ingestion_pins_outputs_before_failing_typed_verification(archive_factory, trip, tmp_path, monkeypatch):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data import ingest

    spec = ArchiveSpec.from_dict(archive_factory([('a.csv', [trip])]))
    work = tmp_path / 'failed'
    def fail(*args):
        descriptor = json.loads((work / 'output_descriptor.json').read_text())
        state = json.loads((work / 'accounting.json').read_text())
        assert descriptor['files'] and state['output_descriptor_sha256']
        raise RuntimeError('typed verification interrupted')
    monkeypatch.setattr(ingest, '_verify_manifest', fail)
    with pytest.raises(RuntimeError, match='typed verification interrupted'):
        ingest.ingest([spec], work, Limits(batch_size=2))
    assert not (work / 'accepted/manifest.json').exists()
