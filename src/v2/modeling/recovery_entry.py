"""Start one bounded recovery in a new workspace; never alter prior evidence."""

import json
import hashlib
import shutil
import time
from pathlib import Path

import psutil
import duckdb

from scripts.stage0_snapshot import save_json
from src.v2.modeling.full_stage import run_full
from src.v2.modeling.pilot import revision
from src.v2.modeling.recovery_grant import record_recovery_authority
from src.v2.modeling.recovery_guard import RecoveryGuard
from src.v2.modeling.recovery_replay import replay_committed_prefix


def start_recovery(prior_root, root):
    prior, root = Path(prior_root).resolve(), Path(root).resolve()
    if prior == root or prior in root.parents or root in prior.parents:
        raise ValueError('prior and recovery workspaces must be separate')
    stop = json.loads((prior / 'resource_stop.json').read_text())
    if stop.get('reason') != 'additional scratch/output disk ceiling':
        raise ValueError('unexpected prior stop reason')
    owner = json.loads((prior / 'full_stage.lock').read_text())
    try:
        if psutil.Process(owner['pid']).create_time() == owner['created']:
            raise RuntimeError('prior worker is still running')
    except psutil.NoSuchProcess:
        pass
    original = (prior / 'authorization.json').read_bytes()
    budget = json.loads((prior / 'budget.json').read_text())
    frozen = json.loads((prior / 'execution_frozen.json').read_text())
    for name, expected in frozen['revision']['code'].items():
        if hashlib.sha256((prior / 'executed_code' / name).read_bytes()).hexdigest() != expected:
            raise ValueError('prior executed code differs')
    existing = {p.name for p in root.iterdir()}
    if not existing:
        record_recovery_authority(root, original, budget, time.time())
    elif existing != {'authorization.json', 'budget.json'}:
        raise ValueError('recovery workspace needs checkpoint-specific recovery')
    guard = RecoveryGuard(root, prior)
    frozen['prior_frozen_sha256'] = guard.pin(prior / 'execution_frozen.json')['sha256']
    frozen['authorization_sha256'] = guard.budget['authorization_sha256']
    frozen['revision'] = revision()
    snapshots = root / 'executed_code'
    snapshots.mkdir()
    for name in frozen['revision']['code']:
        shutil.copyfile(Path(__file__).parent / name, snapshots / name)
    save_json(root / 'execution_frozen.json', frozen)
    save_json(root / 'admission_status.json', {'status': 'PREFLIGHT_PASS_FROZEN'})
    guard.start()
    try:
        replay_committed_prefix(guard, prior)
    finally:
        guard.stop()
    return run_full(root, guard=guard)


def resume_interrupted_replay(prior_root, root):
    """Resume one confirmed interrupted member while retaining its original intent."""
    prior, root = Path(prior_root).resolve(), Path(root).resolve()
    guard = RecoveryGuard(root, prior)
    reader = json.loads((root / 'reader.lock').read_text())
    development = json.loads((root / 'development.lock').read_text())
    if reader.get('pid') != development.get('pid') or not isinstance(reader.get('created'), (int, float)):
        raise ValueError('recovery lock ownership differs')
    try:
        if psutil.Process(reader['pid']).create_time() == reader['created']:
            raise RuntimeError('recovery worker is still running')
    except psutil.NoSuchProcess:
        pass
    intent = root / 'part_0025_source_intent.json'
    state = json.loads(intent.read_text())
    if state.get('member') != 'part_0025' or state.get('scope') != development.get('scope'):
        raise ValueError('interrupted member evidence differs')
    with duckdb.connect(str(root / 'samples.duckdb'), read_only=True) as db:
        marks = db.execute('SELECT member, scope FROM completed_members ORDER BY member').fetchall()
    if marks != [(f'part_{i:04d}', state['scope']) for i in range(25)]:
        raise ValueError('committed replay prefix differs')
    archived = [root / 'interrupted_reader.lock.json', root / 'interrupted_development.lock.json',
                root / 'interrupted_part_0025_intent.json']
    if any(p.exists() for p in archived):
        raise ValueError('interruption evidence already exists')
    frozen_path = root / 'execution_frozen.json'
    previous = json.loads(frozen_path.read_text())
    backup = root / 'execution_frozen_before_monitor_repair.json'
    if backup.exists():
        raise ValueError('revision backup already exists')
    shutil.copyfile(frozen_path, backup)
    new_revision = revision()
    snapshots = root / 'executed_code_monitor_repair'
    snapshots.mkdir()
    for name in new_revision['code']:
        shutil.copyfile(Path(__file__).parent / name, snapshots / name)
    updated = dict(previous, revision=new_revision,
                   previous_revision_sha256=hashlib.sha256(backup.read_bytes()).hexdigest())
    save_json(frozen_path, updated, expected=previous)
    for old, saved in zip((root / 'reader.lock', root / 'development.lock', intent), archived):
        old.rename(saved)
    guard.start()
    try:
        replay_committed_prefix(guard, prior)
    finally:
        guard.stop()
    return run_full(root, guard=guard)
