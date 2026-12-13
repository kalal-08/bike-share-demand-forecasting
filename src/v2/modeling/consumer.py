"""Consume accepted forecasting objects under an independent Stage 4 grant."""

import hashlib
import json
import os
from pathlib import Path
import time

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import ResourceGuard
from src.v2.data.collections import _safe
from src.v2.forecasting.artifacts import Stage3Guard, read_result


class ConsumerGuard(Stage3Guard):
    """Reuse authentication/accounting methods without reopening producer authority."""

    def __init__(self, root):
        root = Path(root).resolve()
        raw = (root / 'authorization.json').read_bytes()
        self.auth = json.loads(raw)
        if (self.auth.get('stage') != 4 or self.auth.get('status') != 'OWNER_APPROVED'
                or self.auth.get('scope') not in {'SYNTHETIC_FIXTURE_ONLY', 'AUTHENTIC_STAGE4'}
                or not self.auth.get('approval_reference')):
            raise ValueError('explicit Stage 4 consumer grant required')
        source = Path(self.auth['input_root']).resolve()
        members = self.auth.get('members')
        if not isinstance(members, list) or not members or any(not isinstance(m, str) for m in members) or len(set(members)) != len(members):
            raise ValueError('explicit unique consumer members required')
        if root == source or root.is_relative_to(source) or source.is_relative_to(root):
            raise ValueError('consumer and producer workspaces must be separate')
        if (root / 'resource_stop.json').exists():
            raise RuntimeError('unresolved consumer resource stop')
        self.limits = self.auth['limits']
        required = ('runtime_seconds', 'max_rss', 'max_disk', 'hash_bytes', 'derived_rows', 'input_rows', 'input_bytes')
        if any(type(self.limits.get(k)) is not int or self.limits[k] <= 0 for k in required):
            raise ValueError('numeric consumer limits required')
        elapsed = time.time() - self.auth['created_epoch']
        if elapsed < 0 or elapsed >= self.limits['runtime_seconds']:
            raise RuntimeError('consumer grant expired or future-dated')
        if self.auth['scope'] == 'AUTHENTIC_STAGE4':
            if psutil.virtual_memory().available < self.limits['min_before_ram']:
                raise RuntimeError('available RAM below launch reserve')
        ResourceGuard.__init__(self, root, max_seconds=self.limits['runtime_seconds'],
            max_rss=self.limits['max_rss'], max_disk=self.limits['max_disk'],
            min_free=self.limits['min_free'], min_available_ram=self.limits['min_available_ram'])
        self.started -= elapsed
        self.budget_path = root / 'budget.json'
        key = hashlib.sha256(raw).hexdigest()
        if self.budget_path.exists():
            self.budget = json.loads(self.budget_path.read_text())
            if self.budget['authorization_sha256'] != key:
                raise ValueError('consumer grant changed; preserve accounting')
        else:
            self.budget = dict(authorization_sha256=key, counters={}, authentication_cache={}, accepted_versions={})
            with self.budget_path.open('x') as stream:
                json.dump(self.budget, stream)

    def reserve(self, name, amount):
        self.check()
        super().reserve(name, amount)

    def start(self):
        if hasattr(self, 'thread') and self.thread.is_alive():
            raise RuntimeError('consumer monitor already running')
        self.stopped.clear()
        super().start()


def read_collection(guard, name, *, members=None):
    """Yield bounded member batches; only the consumer ledger may be mutated."""
    source = Path(guard.auth['input_root']).resolve()
    selected=guard.auth['members'] if members is None else list(members)
    if not selected or len(set(selected))!=len(selected) or not set(selected)<=set(guard.auth['members']):
        raise ValueError('requested members exceed the approved allowlist')
    if name not in {'features.parquet', 'leads.parquet'}:
        raise ValueError('unsupported forecasting output')
    lease = guard.path / 'reader.lock'
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(), created=psutil.Process().create_time()), stream)
        stream.flush()
        os.fsync(stream.fileno())
    owns_monitor = not (hasattr(guard, 'thread') and guard.thread.is_alive())
    try:
        if owns_monitor:
            guard.start()
        path = guard.authenticate(guard.auth['collection'], source)
        collection = json.loads(path.read_text())
        producer_auth = guard.authenticate(dict(path=str(source/'authorization.json'),
            sha256=collection['authorization_sha256']), source)
        # Producer identity remains authoritative; its expired execution clock does not.
        if not producer_auth.is_file() or collection['status'] != 'PASS_RESEARCH_SCOPE':
            raise ValueError('collection is not accepted')
        for key in ('validation', 'metrics'):
            proof_path = guard.authenticate(collection[key], source)
            if key == 'validation' and json.loads(proof_path.read_text())['status'] != 'PASS_RESEARCH_SCOPE':
                raise ValueError('collection validation is not accepted')
        if not set(selected) <= set(collection['members']):
            raise ValueError('requested member is outside the accepted collection')
        for member_name in sorted(selected):
            member = collection['members'][member_name]
            local = _safe(source/member_name, source)
            manifest = json.loads(guard.authenticate(member['output'], local).read_text())
            synthetic = manifest['scope'] == 'SYNTHETIC_FIXTURE_ONLY'
            if synthetic != (guard.auth['scope'] == 'SYNTHETIC_FIXTURE_ONLY'):
                raise ValueError('consumer scope differs from source')
            output = guard.authenticate(manifest['outputs'][name], local)
            with pq.ParquetFile(output) as parquet:
                guard.reserve('input_rows', parquet.metadata.num_rows)
            guard.reserve('input_bytes', output.stat().st_size)
            yield from read_result(local, member['output'], guard, name)
    finally:
        if owns_monitor:
            guard.stop()
        # Preserve ownership evidence, including failures; unknown locks are never removed.
        lease.rename(guard.path / f'reader_owner_{time.time_ns()}.json')
