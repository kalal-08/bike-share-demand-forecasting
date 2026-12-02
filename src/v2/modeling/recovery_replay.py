"""Verify the committed training prefix before continuing the same database."""

import json
from pathlib import Path

import pandas as pd

from scripts.stage0_snapshot import save_json
from src.v2.modeling.development import prepare_development
from src.v2.modeling.full_stage import FEATURES
from src.v2.modeling.recovery_storage import verify_replayed_samples


def replay_committed_prefix(guard, prior_root):
    prior = Path(prior_root).resolve()
    members = guard.auth['members']
    if len(members) != 577 or members[:138] != [f'part_{i:04d}' for i in range(138)]:
        raise ValueError('unexpected approved development prefix')
    if not hasattr(guard, 'thread') or not guard.thread.is_alive():
        raise ValueError('recovery resource monitor must be running')
    target = guard.path / 'samples.duckdb'
    receipt = guard.path / 'recovery_verified.json'
    if receipt.exists():
        raise ValueError('existing recovery receipt requires explicit authenticated reuse')
    original = prior / 'samples.duckdb'
    wal = prior / 'samples.duckdb.wal'
    if not original.is_file() or not wal.is_file():
        raise ValueError('original sample database and WAL required')
    def pinned(path):
        cached = guard.budget['authentication_cache'].get(str(path))
        if cached:
            guard.authenticate(cached['pin'], prior)
            return cached['pin']
        return guard.pin(path)
    original_pin, wal_pin = pinned(original), pinned(wal)
    blocks = {b['role']: b for b in guard.auth['evaluation']['blocks']}
    specs = [(f['name'] + '_' + d, d, pd.Timestamp(f['fit_cutoff']))
             for f in guard.auth['evaluation']['folds'] for d in ('arrivals', 'departures')]
    specs += [('final_' + d, d, pd.Timestamp(blocks['calibration']['start']))
              for d in ('arrivals', 'departures')]
    prepare_development(guard, specs, FEATURES, guard.auth['policy']['training_cap'],
                        pd.Timestamp(blocks['validation']['start']), pd.Timestamp(blocks['validation']['end']),
                        members=members[:138])
    guard.authenticate(original_pin, prior)
    guard.authenticate(wal_pin, prior)
    tables = verify_replayed_samples(original, target, guard)
    guard.authenticate(original_pin, prior)
    guard.authenticate(wal_pin, prior)
    result = dict(status='PASS_EXACT_MIGRATION', authorization_sha256=guard.budget['authorization_sha256'],
                  original_database=original_pin, original_wal=wal_pin,
                  database=guard.pin(target), tables=tables, replayed_members=138)
    save_json(receipt, result)
    return result
