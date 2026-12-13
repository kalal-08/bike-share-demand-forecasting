"""Build linked Stage 4 recovery authority without altering the closed grant."""

import hashlib
import json
import os
from copy import deepcopy
from pathlib import Path


def prepare_recovery_authority(original_bytes, original_budget, created_epoch):
    original = json.loads(original_bytes)
    original_hash = hashlib.sha256(original_bytes).hexdigest()
    if (original.get('purpose') != 'STAGE4_FULL_CONDITIONAL'
            or original_budget.get('authorization_sha256') != original_hash):
        raise ValueError('original grant and accounting do not match')
    if not isinstance(created_epoch, (int, float)) or created_epoch <= original['created_epoch']:
        raise ValueError('invalid recovery clock')
    grant = deepcopy(original)
    grant['created_epoch'] = created_epoch
    grant['approval_reference'] = 'Owner approved revised Stage 4 recovery scope in conversation'
    grant['prior_authorization_sha256'] = original_hash
    grant['recovery_scope'] = 'MIGRATE_COMMITTED_SAMPLES_AND_RETRY_PART_0138_ONCE'
    grant['clock_basis'] = 'Recovery grant recording through acceptance and cleanup'
    grant['limits']['runtime_seconds'] = 28800
    grant['limits']['max_disk'] = 20 * 1024**3
    grant['limits']['hash_bytes'] = original_budget.get('counters', {}).get('hash_bytes', 0) + 20 * 1024**3
    counters = deepcopy(original_budget.get('counters', {}))
    if any(type(v) is not int or v < 0 or v > grant['limits'][k]
           for k, v in counters.items() if k in grant['limits']):
        raise ValueError('original cumulative accounting invalid')
    return grant, counters


def record_recovery_authority(root, original_bytes, original_budget, created_epoch):
    """Record a new grant and inherited budget without overwriting prior files."""
    root = Path(root)
    if not root.is_dir() or any(root.iterdir()):
        raise ValueError('recovery workspace must be an existing empty directory')
    grant, counters = prepare_recovery_authority(original_bytes, original_budget, created_epoch)
    raw = (json.dumps(grant, sort_keys=True, indent=2) + '\n').encode()
    budget = {'authorization_sha256': hashlib.sha256(raw).hexdigest(), 'counters': counters,
              'authentication_cache': {}, 'accepted_versions': {}}
    for name, data in (('authorization.json', raw),
                       ('budget.json', (json.dumps(budget, sort_keys=True, indent=2) + '\n').encode())):
        with (root / name).open('xb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    return grant, budget
