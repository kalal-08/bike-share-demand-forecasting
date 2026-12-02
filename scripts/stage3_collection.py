"""Read the authenticated Stage 3 collection through its member readers."""

import json
from pathlib import Path

from src.v2.data.collections import _pin, _safe
from src.v2.forecasting.artifacts import read_result
from src.v2.forecasting.controller import PartitionGuard


def read_collection(root, ref, aggregate, name):
    root = Path(root).resolve()
    path = _safe(ref['path'], root)
    aggregate.reserve('hash_bytes', path.stat().st_size)
    if _pin(path, aggregate.check_time) != ref:
        raise ValueError('collection manifest authentication differs')
    manifest = json.loads(path.read_text())
    if manifest['status'] != 'PASS_RESEARCH_SCOPE':
        raise ValueError('collection is not accepted')
    if manifest['authorization_sha256'] != aggregate.state['authorization_sha256']:
        raise ValueError('collection grant differs')
    for key in ('validation', 'metrics'):
        pin = manifest[key]
        proof = _safe(pin['path'], root)
        aggregate.reserve('hash_bytes', proof.stat().st_size)
        if _pin(proof, aggregate.check_time) != pin:
            raise ValueError('collection proof authentication differs')
    for member_name, member in sorted(manifest['members'].items()):
        local = _safe(root / member_name, root)
        guard = PartitionGuard(local, aggregate)
        yield from read_result(local, member['output'], guard, name)
