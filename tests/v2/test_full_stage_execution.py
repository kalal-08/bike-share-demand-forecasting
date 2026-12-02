import hashlib
import json
import time
from pathlib import Path

import pytest

from scripts.stage0_snapshot import save_json
from scripts.stage2_full_execution import FullStageMeter, main


def setup_workspace(work):
    limits = dict(
        runtime_seconds=60,
        synthetic_seconds=10,
        max_rss=2 * 1024**3,
        max_disk=64 * 1024**2,
        min_free=0,
        min_ram_before=0,
        min_ram_during=0,
        hash_bytes=10 * 1024**2,
        source_reads=1000,
        endpoint_projections=2000,
        derived_relation_reads=5000,
        identity_selects=10,
        identity_probes=100,
        derived_artifact_rows=1000,
        candidate_source_ids=50,
        final_cohort_max=10,
        final_panel_rows_max=1000,
    )
    auth = dict(
        created_epoch=time.time(),
        limits=limits,
        owner_basis="Unit test workspace"
    )
    save_json(work / 'authorization.json', auth)
    auth_sha = hashlib.sha256((work / 'authorization.json').read_bytes()).hexdigest()
    budget = dict(
        authorization_sha256=auth_sha,
        status='READY_FOR_STAGE2_FULL',
        phase='init',
        source_reads=0,
        endpoint_projections=0,
        hash_bytes=0,
        identity_selects=0,
        identity_probes=0,
    )
    save_json(work / 'budget.json', budget)
    return FullStageMeter(work)


def test_full_stage_meter_reserves_and_enforces_limits(tmp_path):
    meter = setup_workspace(tmp_path)
    meter.reserve('source_reads', 500)
    assert meter.budget['source_reads'] == 500
    with pytest.raises(RuntimeError, match='source_reads ceiling'):
        meter.reserve('source_reads', 600)

    meter.reserve_identity_query(50)
    assert meter.budget['identity_selects'] == 1
    assert meter.budget['identity_probes'] == 50

    meter.reserve('identity_scan_rows', 10)
    assert meter.budget['identity_probes'] == 60


def test_launch_lock_prevents_concurrent_runs(tmp_path):
    setup_workspace(tmp_path)
    (tmp_path / 'worker.lock').write_text('existing')
    with pytest.raises(FileExistsError):
        main(tmp_path)
