"""Apply recovery limits across old evidence and the new workspace."""

from pathlib import Path
import hashlib
import json

from scripts.stage0_snapshot import LimitExceeded
from src.v2.modeling.consumer import ConsumerGuard


class RecoveryGuard(ConsumerGuard):
    def __init__(self, root, prior_root):
        if not (Path(root) / 'budget.json').is_file():
            raise ValueError('recovery accounting must inherit previous counters')
        super().__init__(root)
        prior = Path(prior_root).resolve()
        if prior == self.path or prior in self.path.parents or self.path in prior.parents:
            raise ValueError('recovery and previous workspaces must be separate')
        if self.auth.get('recovery_scope') != 'MIGRATE_COMMITTED_SAMPLES_AND_RETRY_PART_0138_ONCE':
            raise ValueError('missing scoped recovery authorization')
        old_grant = (prior / 'authorization.json').read_bytes()
        old_budget = json.loads((prior / 'budget.json').read_text())
        old_hash = hashlib.sha256(old_grant).hexdigest()
        if (self.auth.get('prior_authorization_sha256') != old_hash
                or old_budget.get('authorization_sha256') != old_hash):
            raise ValueError('prior grant linkage differs')
        if any(self.budget['counters'].get(k, 0) < value
               for k, value in old_budget['counters'].items()):
            raise ValueError('recovery accounting omits prior charges')
        self.extra_files = tuple(p for p in prior.rglob('*') if p.is_file())
        if not self.extra_files:
            raise ValueError('previous recovery evidence is missing')

    def check(self):
        try:
            super().check()
        except OSError as exc:
            raise LimitExceeded('recovery resource census failed') from exc
        new_bytes = 0
        for path in self.path.rglob('*'):
            try:
                if path.is_file():
                    new_bytes += path.stat().st_size
            except FileNotFoundError:
                # Atomic budget updates can remove a temporary file during the census.
                continue
            except OSError as exc:
                raise LimitExceeded('recovery disk census failed') from exc
        if new_bytes >= 8 * 1024**3 - 16 * 1024**2:
            raise LimitExceeded('recovery additional disk ceiling')
        database = self.path / 'samples.duckdb'
        if database.exists() and database.stat().st_size >= 1024**3:
            raise LimitExceeded('recovery sample database ceiling')
