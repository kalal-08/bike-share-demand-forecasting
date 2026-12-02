"""Sequential, prospectively budgeted source-once admission for an approved batch."""

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import time
import urllib.request
import zipfile
from pathlib import Path

import psutil

from scripts.stage0_audit import LimitExceeded, digest, validate_member
from scripts.stage0_snapshot import save_json
from scripts.stage1_october import amend, finish_acceptance
from scripts.stage1_october_cleanup import plan_files, verify_source_cache
from scripts.stage1_cleanup import append_event, delete_exact
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data import acquire, collections as logical, fresh
from src.v2.data.april_pilot import PilotGuard, disk_census
from src.v2.data.ingest import timed_operation

ROOT = Path(__file__).resolve().parents[1]
AUTH = ROOT/'artifacts/v2/ingest/batch1_authorization_v1.json'
WORK = ROOT/'data/v2/stage1/batch1_202411_202502'


class BatchLedger:
    """Monthly durable counters are authoritative; aggregate totals are derived."""

    def __init__(self, work, grant):
        self.work, self.grant = Path(work).resolve(), grant
        prefix = grant.get('month_directory_prefix', 'batch1_')
        if (not re.fullmatch(r'[A-Za-z][A-Za-z0-9]*_', prefix) or
                ('work_relative_path' in grant and not self.work.name.startswith(prefix))):
            raise ValueError('batch month prefix differs from approved namespace')
        self.work.mkdir(parents=True, exist_ok=True)
        authority = self.work/'authorization.json'
        if authority.exists():
            if json.loads(authority.read_text()) != grant:
                raise ValueError('batch authorization differs from durable anchor')
        else:
            save_json(authority, grant)
        self.authorization = logical._pin(authority, lambda: None)
        self.month_recoveries = {}
        for receipt in sorted(self.work.glob('month_recovery_??????_v1.json')):
            recovery = json.loads(receipt.read_text())
            month = recovery['source_month']
            original = self.original_month_path(month)
            replacement = original.with_name(original.name+'_recovery1')
            anchor = logical._pin(receipt, lambda: None)
            if (recovery['status'] != 'OWNER_APPROVED_REPLACEMENT_IDENTITY_RECOVERY'
                    or recovery['base_authorization'] != self.authorization
                    or Path(recovery['original_work']) != original
                    or Path(recovery['replacement_work']) != replacement
                    or recovery['replacement_identity_builds'] != 1
                    or recovery['additional_source_row_reservations'] != 0 or recovery['downloads'] != 0
                    or recovery['deadline_epoch'] > recovery['execution_start_epoch']+recovery['execution_seconds']+1
                    or logical._pin(original/'budget.json', lambda: None) != recovery['original_budget']):
                raise ValueError('recovery authority, namespace or original debt differs')
            activation = self.work/f'month_recovery_activation_{month.replace("-", "")}_v1.json'
            active = activation.exists()
            if active and json.loads(activation.read_text()).get('authorization') != anchor:
                raise ValueError('recovery activation lacks its authorization pin')
            self.month_recoveries[month] = (recovery, anchor, active)
        self.finalization_extension = None
        extension_path = self.work/'august_finalization_authorization_v1.json'
        finalization_seconds = 2400
        july_extension = self.work/'july_finalization_authorization_v1.json'
        if july_extension.exists():
            if extension_path.exists() or grant.get('artifact_prefix') != 'batch3':
                raise ValueError('finalization authority conflicts with the batch scope')
            extension_path, finalization_seconds = july_extension, 18000
        if extension_path.exists():
            extension = json.loads(extension_path.read_text())
            previous = self.month_recoveries.get(extension['source_month'])
            if (not previous or not previous[2]
                    or (finalization_seconds == 18000 and
                        (extension['source_month'] != '2026-07' or
                         extension.get('base_authorization') != self.authorization))
                    or extension['status'] != 'OWNER_APPROVED_TIME_ONLY_FINALIZATION'
                    or extension['recovery_authorization_sha256'] != previous[1]['sha256']
                    or extension['execution_seconds'] != finalization_seconds
                    or extension['deadline_epoch'] > extension['execution_start_epoch']+finalization_seconds+1
                    or any(extension[k] != 0 for k in ('additional_source_row_reservations',
                                                       'downloads', 'replacement_identity_builds'))
                    or extension['physical_and_aggregate_limits'] != 'UNCHANGED'):
                raise ValueError('finalization authority expands scope or lacks recovery linkage')
            self.finalization_extension = extension
        self.closeout_extension = None
        closeout_path = self.work/'august_closeout_authorization_v1.json'
        if closeout_path.exists():
            extension = json.loads(closeout_path.read_text())
            prior = self.work/'august_finalization_authorization_v1.json'
            if (not self.finalization_extension
                    or extension['status'] != 'OWNER_APPROVED_CLOSEOUT_ONLY'
                    or extension['source_month'] != self.finalization_extension['source_month']
                    or extension['previous_finalization_authorization_sha256'] != logical._pin(prior, lambda: None)['sha256']
                    or extension['execution_seconds'] != 1200
                    or extension['deadline_epoch'] > extension['execution_start_epoch']+1201
                    or any(extension[k] != 0 for k in ('additional_source_row_reservations', 'downloads', 'replacement_identity_builds'))
                    or extension['physical_and_aggregate_limits'] != 'UNCHANGED'):
                raise ValueError('closeout authority expands scope or lacks prior linkage')
            self.closeout_extension = extension
        extension_path = self.work/'archive_request_extension_v1.json'
        self.request_extension = None
        self.request_extension_pin = None
        self.request_extensions = {}
        extension_paths = ([extension_path] if extension_path.exists() else []) + sorted(
            self.work.glob('archive_request_extension_??????_v1.json'))
        for extension_path in extension_paths:
            extension = json.loads(extension_path.read_text())
            if (extension['status'] != 'OWNER_APPROVED_ARCHIVE_REQUEST_EXTENSION'
                    or extension['base_authorization'] != self.authorization
                    or extension['source_month'] not in grant['months']
                    or extension['original_archive_attempts'] != grant['archive_http_attempts']
                    or type(extension['additional_archive_attempts']) is not int
                    or extension['additional_archive_attempts'] != 1):
                raise ValueError('archive request amendment differs from original authority')
            month = extension['source_month']
            if month in self.request_extensions:
                raise ValueError('duplicate archive request amendment for month')
            extension_pin = logical._pin(extension_path, lambda: None)
            self.request_extensions[month] = (extension, extension_pin)
            if extension_path.name == 'archive_request_extension_v1.json':
                self.request_extension = extension
                self.request_extension_pin = extension_pin
        path = self.work/'clock.json'
        now, monotonic = time.time(), time.monotonic()
        if path.exists():
            old = json.loads(path.read_text())
            if (now < old['epoch'] or monotonic < old['monotonic'] or
                    abs((now-old['epoch'])-(monotonic-old['monotonic'])) > 10):
                raise LimitExceeded('batch clock discontinuity; elapsed debt requires review')
        else:
            save_json(path, dict(epoch=now, monotonic=monotonic))

    def original_month_path(self, month):
        if month not in self.grant['months']:
            raise ValueError('month outside approved batch')
        return self.work.parent/(self.grant.get('month_directory_prefix', 'batch1_')+month.replace('-', ''))

    def month_path(self, month):
        original = self.original_month_path(month)
        recovery = self.month_recoveries.get(month)
        return Path(recovery[0]['replacement_work']) if recovery and recovery[2] else original

    def recovery_for(self, work):
        return next((r for r, _, active in self.month_recoveries.values()
                     if active and Path(r['replacement_work']) == Path(work).resolve()), None)

    def recovery_deadline(self, work):
        recovery = self.recovery_for(work)
        extension = self.closeout_extension or self.finalization_extension
        return (extension['deadline_epoch'] if extension and recovery
                and extension['source_month'] == recovery['source_month'] else recovery['deadline_epoch'])

    def open_month(self, month):
        path = self.month_path(month)
        path.mkdir(exist_ok=True)
        budget = path/'budget.json'
        if budget.exists():
            if json.loads(budget.read_text())['authorization_sha256'] != self.authorization['sha256']:
                raise ValueError('monthly authorization anchor differs')
        else:
            save_json(budget, dict(status='PENDING', source_month=month,
                authorization_sha256=self.authorization['sha256'], month_start_epoch=time.time(),
                reserved_rows=0, downloaded_payload_reserved_bytes=0, metadata_requests=0,
                metadata_body_reserved_bytes=0, archive_requests=0, initial_identity_build_reserved=False,
                monthly_slice_seconds=self.grant['monthly_initial_seconds'], failures=[]))
        return path

    def totals(self):
        rows = payload = 0
        for month in self.grant['months']:
            path = self.month_path(month)/'budget.json'
            if path.exists():
                state = json.loads(path.read_text())
                if state['authorization_sha256'] != self.authorization['sha256']:
                    raise ValueError('foreign monthly accounting')
                recovery = self.recovery_for(path.parent)
                if recovery:
                    old = json.loads(Path(recovery['original_budget']['path']).read_text())
                    for key in ('reserved_rows', 'downloaded_payload_reserved_bytes', 'archive_requests',
                                'metadata_requests', 'metadata_body_reserved_bytes'):
                        if state.get(key, 0) != old.get(key, 0):
                            raise ValueError('recovery cannot reset, duplicate or add source debt')
                rows += state['reserved_rows']
                payload += state['downloaded_payload_reserved_bytes']
        return dict(reserved_rows=rows, cumulative_reserved_rows=rows+self.grant['inherited_row_reservations'],
                    downloaded_payload_reserved_bytes=payload)

    def archive_attempt_limit(self, month):
        extra = self.request_extensions.get(month)
        return self.grant['archive_http_attempts']+(extra[0]['additional_archive_attempts']
            if extra is not None else 0)

    def charge(self, work, kind, count):
        if type(count) is not int or count <= 0:
            raise ValueError('reservations require positive integer counts; no refunds')
        work = Path(work).resolve()
        if self.recovery_for(work):
            raise ValueError('recovery requires zero new source rows, requests and payload')
        state = json.loads((work/'budget.json').read_text())
        if work != self.month_path(state['source_month']):
            raise ValueError('foreign monthly namespace')
        key, monthly_cap, aggregate_cap = {
            'rows': ('reserved_rows', self.grant['monthly_row_reservations'], self.grant['additional_row_reservations']),
            'payload': ('downloaded_payload_reserved_bytes', self.grant['monthly_downloaded_payload_bytes'], self.grant['downloaded_payload_bytes']),
            'archive_requests': ('archive_requests', self.grant['archive_http_attempts'], None),
            'metadata_requests': ('metadata_requests', self.grant['metadata_http_attempts'], None),
            'metadata_body': ('metadata_body_reserved_bytes', self.grant['metadata_body_bytes'], None),
        }[kind]
        extension = None
        if kind == 'archive_requests':
            monthly_cap = self.archive_attempt_limit(state['source_month'])
            extra = self.request_extensions.get(state['source_month'])
            if extra is not None:
                extension = extra[1]
                if state.get('archive_request_extension', extension) != extension:
                    raise ValueError('durable archive request extension differs')
        if state.get(key, 0)+count > monthly_cap:
            raise LimitExceeded(f'monthly {kind} ceiling')
        if aggregate_cap is not None and self.totals()[key]+count > aggregate_cap:
            raise LimitExceeded(f'aggregate {kind} ceiling')
        if kind == 'rows' and self.totals()['cumulative_reserved_rows']+count > self.grant['cumulative_row_ceiling']:
            raise LimitExceeded('cumulative row ceiling')
        changes = {key: state.get(key, 0)+count}
        if extension is not None:
            changes['archive_request_extension'] = extension
        amend(work, **changes)

    def reserve_time(self, work, phase, estimate):
        now = time.time()
        remaining = self.grant['task_start_epoch']+self.grant['execution_seconds']-now
        if estimate+self.grant['closeout_reserved_seconds'] > remaining:
            raise LimitExceeded('phase plus batch closeout exceeds remaining runtime')
        recovery = self.recovery_for(work)
        if recovery:
            if now+estimate >= self.recovery_deadline(work):
                raise LimitExceeded('approved recovery runtime exhausted')
            return
        if Path(work).resolve() == self.work:
            return
        state = json.loads((Path(work)/'budget.json').read_text())
        if state.get('month_closed_epoch') is not None:
            return
        elapsed = now-state['month_start_epoch']
        ceiling = state['monthly_slice_seconds']
        if elapsed+estimate > ceiling:
            progress = state.get('progress', {})
            basis = state.get('extension_progress_basis', {})
            if (not progress or now-progress['epoch'] > 600 or progress.get('completed', 0) <= 0 or
                    (basis.get('phase') == progress.get('phase') and
                     progress['completed'] <= basis.get('completed', -1))):
                raise LimitExceeded('monthly slice extension requires recent forward progress')
            ceiling = min(self.grant['monthly_max_seconds'], max(ceiling+1800, int(elapsed+estimate+1)))
            if elapsed+estimate > ceiling:
                raise LimitExceeded('monthly maximum runtime')
            extensions = state.get('runtime_extensions', [])
            extensions.append(dict(epoch=now, previous=state['monthly_slice_seconds'], seconds=ceiling,
                                   progress=progress))
            amend(work, monthly_slice_seconds=ceiling, runtime_extensions=extensions,
                  extension_progress_basis=dict(phase=progress['phase'], completed=progress['completed']))
        if elapsed >= self.grant['monthly_max_seconds']:
            raise LimitExceeded('monthly maximum runtime')


def metadata_open(request):
    return urllib.request.build_opener(acquire._NoRedirect).open(request, timeout=20)


def source_metadata(ledger, work, month, guard):
    """Read only bounded official headers and ZIP directory bytes, not CSV rows."""
    path = work/'official-metadata.json'
    url = f'https://s3.amazonaws.com/tripdata/{month.replace("-", "")}-citibike-tripdata.zip'
    if path.exists():
        saved = json.loads(path.read_text())
        anchor = json.loads((work/'budget.json').read_text()).get('metadata_pin')
        if not anchor or logical._pin(path, guard) != anchor:
            raise ValueError('metadata cache lacks its matching durable anchor')
        if saved['requests'][0]['url'] != url:
            raise ValueError('metadata cache URL differs')
        return saved
    ledger.charge(work, 'metadata_requests', 1)
    guard()
    with metadata_open(urllib.request.Request(url, method='HEAD', headers={'Accept-Encoding': 'identity'})) as response:
        headers = dict(response.headers)
        size = int(headers['Content-Length'])
        etag = headers['ETag']
        if response.status != 200 or size <= 0 or size > ledger.grant['monthly_downloaded_payload_bytes']:
            raise ValueError('official archive size/status exceeds admission')
        if not etag.startswith('"') or not etag.endswith('"'):
            raise ValueError('strong source ETag required')
    head = dict(url=url, status=200, headers=headers)
    save_json(work/'metadata-head.json', head)
    count = min(size, 65557)
    ledger.charge(work, 'metadata_requests', 1)
    ledger.charge(work, 'metadata_body', count)
    ledger.charge(work, 'payload', count)
    guard()
    with metadata_open(urllib.request.Request(url, headers={'Accept-Encoding': 'identity',
            'If-Match': etag, 'Range': f'bytes={size-count}-{size-1}'})) as response:
        if (response.status != 206 or response.headers.get('ETag') != etag or
                response.headers.get('Content-Range') != f'bytes {size-count}-{size-1}/{size}' or
                int(response.headers.get('Content-Length', '-1')) != count):
            raise ValueError('official range status/entity differs')
        tail = response.read(count+1)
        if len(tail) != count:
            raise ValueError('official suffix length differs')
    with zipfile.ZipFile(io.BytesIO(tail)) as archive:
        infos = archive.infolist()
        if not infos or len({x.filename for x in infos}) != len(infos):
            raise ValueError('official member set empty/duplicated')
        if sum(i.file_size for i in infos) > ledger.grant['max_uncompressed_bytes']:
            raise LimitExceeded('official uncompressed size exceeds admission')
        members = []
        for info in infos:
            validate_member(info, max_ratio=ledger.grant['max_compression_ratio'], max_size=ledger.grant['max_member_bytes'])
            if info.is_dir() or not info.filename.endswith('.csv'):
                raise ValueError('unsupported official member')
            members.append(dict(name=info.filename, uncompressed_bytes=info.file_size,
                                compressed_bytes=info.compress_size, crc32=info.CRC))
    result = dict(requests=[head, dict(url=url, status=206, payload_bytes=count,
        payload_sha256=hashlib.sha256(tail).hexdigest(), members=members)],
        provider_checksum='NOT_VERIFIED', independent_published_member_list='NOT_VERIFIED')
    save_json(path, result)
    amend(work, metadata_pin=logical._pin(path, guard))
    return result


def cleanup_dependencies(value, base):
    """Retain real file dependencies even under ambiguous root/work field names."""
    result = set()
    if isinstance(value, dict):
        for child in value.values():
            result.update(cleanup_dependencies(child, base))
    elif isinstance(value, list):
        for child in value:
            result.update(cleanup_dependencies(child, base))
    elif isinstance(value, str) and value.strip():
        try:
            path = Path(value)
            path = path if path.is_absolute() else Path(base)/path
            if path.exists():
                result.add(path.resolve())
        except (OSError, ValueError):
            pass
    return result


class BatchGuard(PilotGuard):
    """Enforce both monthly and aggregate ownership, including original raw ZIPs."""

    def __init__(self, ledger, work, external):
        self.ledger, self.grant = ledger, ledger.grant
        self.external = tuple(Path(p).resolve() for p in external)
        self.peak_external = self.peak_all_owned = self.peak_monthly = 0
        self.last_progress = 0
        g = self.grant
        limits = dict(max_rss=g['max_aggregate_rss'], total_stage1_bytes=g['stage1_total_bytes'],
            min_free=g['min_free_bytes'], min_available_runtime=g['min_available_runtime'],
            new_pilot_bytes=g['new_owned_bytes_all_paths'], original_baseline_bytes=g['stage1_original_baseline_bytes'],
            additional_stage1_bytes=g['stage1_additional_bytes'])
        remaining = g['task_start_epoch']+g['execution_seconds']-time.time()-g['closeout_reserved_seconds']
        if remaining <= 0:
            raise LimitExceeded('batch runtime exhausted; closeout only')
        owned = [ledger.work]+[ledger.month_path(m) for m in g['months']]
        for recovery, _, _ in ledger.month_recoveries.values():
            owned.extend(Path(recovery[k]) for k in ('original_work', 'replacement_work'))
        owned = list(dict.fromkeys(owned))
        super().__init__(ledger.work.parent, work, limits, remaining, owned_paths=owned)
        if recovery := ledger.recovery_for(work):
            self.max_seconds = min(self.max_seconds, ledger.recovery_deadline(work)-time.time())

    def external_bytes(self):
        total = 0
        for path in self.external:
            if path.exists():
                if path.is_symlink() or path.is_junction() or not path.is_file():
                    raise ValueError('raw ownership path is not an ordinary file')
                total += path.stat().st_size
        return total, total

    def _owned_sizes(self):
        external = self.external_bytes()[0]
        sizes = self.sampled_owned_sizes
        monthly = sum(n for p, n in sizes.items() if Path(p).is_relative_to(self.work))+external
        if recovery := self.ledger.recovery_for(self.work):
            monthly += sum(n for p, n in sizes.items() if Path(p).is_relative_to(recovery['original_work']))
        # Every original acquired by this batch remains owned after its month closes.
        raw_total = 0
        root = self.external[0].parent if self.external else ROOT/'data/raw'
        for month in self.grant['months']:
            for p in (root/f'{month.replace("-", "")}-citibike-tripdata.zip',
                      root/f'{month.replace("-", "")}-citibike-tripdata.zip.october.partial'):
                if p.exists():
                    if p.is_symlink() or p.is_junction() or not p.is_file():
                        raise ValueError('batch raw ownership boundary differs')
                    raw_total += p.stat().st_size
        raw_total = max(raw_total, external)
        legacy = (
            Path(__file__), ROOT/'tests/v2/test_batch1.py', AUTH,
            ROOT/'artifacts/v2/ingest/batch1_execution_report.md',
            ROOT/'artifacts/v2/ingest/batch1_validation.json',
            ROOT/'artifacts/v2/ingest/batch1_inventory.json')
        paths = [logical._safe(ROOT/name, ROOT) for name in self.grant['owned_companions']] if 'owned_companions' in self.grant else legacy
        for extension, _ in self.ledger.request_extensions.values():
            paths = list(paths)+[logical._safe(ROOT/name, ROOT)
                for name in extension.get('additional_owned_companions', [])]
        for recovery, _, _ in self.ledger.month_recoveries.values():
            paths = list(paths)+[logical._safe(ROOT/name, ROOT)
                for name in recovery.get('additional_owned_companions', [])]
        companions = sum(p.stat().st_size for p in set(paths) if p.exists())
        return monthly, sum(sizes.values())+raw_total+companions

    def _sample(self):
        sampled = super()._sample()
        if sampled:
            if self.work != self.ledger.work:
                state = json.loads((self.work/'budget.json').read_text())
                elapsed = state.get('month_closed_epoch', time.time())-state['month_start_epoch']
                if elapsed >= state['monthly_slice_seconds']:
                    raise LimitExceeded('monthly runtime slice expired; preserve checkpoints')
            monthly, total = self._owned_sizes()
            self.peak_monthly = max(self.peak_monthly, monthly)
            self.peak_all_owned = max(self.peak_all_owned, total)
            self.peak_external = max(self.peak_external, self.external_bytes()[0])
            if monthly >= self.grant['monthly_new_owned_bytes']-16*1024**2:
                raise LimitExceeded('monthly all-path disk ceiling')
            if total >= self.grant['new_owned_bytes_all_paths']-16*1024**2:
                raise LimitExceeded('batch all-path disk ceiling')
        return sampled

    def reserve_additional(self, growth):
        super().reserve_additional(growth)
        _, _, _, self.sampled_owned_sizes = disk_census(self.path, self.owned_paths)
        monthly, total = self._owned_sizes()
        if monthly+growth >= self.grant['monthly_new_owned_bytes']-16*1024**2:
            raise LimitExceeded('monthly all-path disk reservation')
        if total+growth >= self.grant['new_owned_bytes_all_paths']-16*1024**2:
            raise LimitExceeded('batch all-path disk reservation')
        if shutil.disk_usage(self.path).free-growth < self.grant['min_free_bytes']+16*1024**2:
            raise LimitExceeded('phase reservation violates free disk reserve')

    def begin_phase(self, name, estimate, reason, workload, recovery):
        if name == 'monthly_registered_cleanup_and_closeout':
            estimate = max(estimate, self.grant.get('monthly_closeout_reserved_seconds', 900))
        # October measured this combined phase above the library's initial estimate.
        if name in {'identity_build', 'identity_verification'}:
            measured_recovery = name == 'identity_verification' and self.ledger.recovery_for(self.work)
            finalizing = measured_recovery and self.ledger.finalization_extension is not None
            estimate = max(estimate, 1200 if finalizing else (1800 if measured_recovery else 3600))
        self.ledger.reserve_time(self.work, name, estimate)
        self.check()
        state = json.loads((self.work/'budget.json').read_text())
        phases = state.get('phase_reservations', [])
        phases.append(dict(name=name, estimated_seconds=estimate, started_epoch=time.time(),
                           reason=reason, workload=workload, recovery=recovery))
        amend(self.work, phase_reservations=phases)
        print(json.dumps(dict(month=state['source_month'], phase=name, estimated_seconds=estimate)), flush=True)

    def progress(self, phase, completed, **details):
        if time.monotonic()-self.last_progress < 30:
            return
        self.last_progress = time.monotonic()
        progress = dict(phase=phase, completed=completed, epoch=time.time(), **details)
        amend(self.work, progress=progress)
        # Extend while the main worker is making measurable progress, not from a
        # watchdog thread racing durable row reservations at the slice boundary.
        self.ledger.reserve_time(self.work, phase, 900)
        print(json.dumps(progress), flush=True)

    def measurements(self):
        value = super().measurements()
        value.pop('peak_additional_disk_bytes', None)
        value.update(sampled_peak_batch_owned_bytes_all_locations=self.peak_all_owned,
                     sampled_peak_monthly_owned_bytes_all_locations=self.peak_monthly,
                     sampled_peak_external_raw_bytes=self.peak_external,
                     charged_batch_elapsed_seconds=time.time()-self.grant['task_start_epoch'])
        return value


def validate_suffix(raw, observation, guard):
    count = observation['payload_bytes']
    with Path(raw).open('rb') as stream:
        stream.seek(-count, 2)
        guard()
        if hashlib.sha256(stream.read(count)).hexdigest() != observation['payload_sha256']:
            raise ValueError('retained archive differs from observed official suffix')


def preflight_transfer(ledger, work, raw, remote):
    """Refuse known unaffordable transfers before consuming another HTTP attempt."""
    if (work/'transfer_complete.json').exists():
        return
    partial = Path(raw).with_suffix(Path(raw).suffix+'.october.partial')
    offset = 0
    if partial.exists():
        checkpoint = work/'transfer_prefix.json'
        if not checkpoint.exists():
            raise ValueError('unanchored transfer prefix')
        prefix = json.loads(checkpoint.read_text())
        if prefix['metadata'] != remote or prefix['bytes'] != partial.stat().st_size:
            raise ValueError('transfer prefix descriptor differs')
        offset = prefix['bytes']
    remaining = remote['bytes']-offset
    if remaining < 0:
        raise ValueError('transfer prefix exceeds archive size')
    state = json.loads((work/'budget.json').read_text())
    monthly = ledger.grant['monthly_downloaded_payload_bytes']-state['downloaded_payload_reserved_bytes']
    aggregate = ledger.grant['downloaded_payload_bytes']-ledger.totals()['downloaded_payload_reserved_bytes']
    if remaining > min(monthly, aggregate):
        raise LimitExceeded('remaining transfer exceeds payload allowance')
    if shutil.disk_usage(Path(raw).parent).free-remaining < ledger.grant['min_free_bytes']+16*1024**2:
        raise LimitExceeded('transfer reservation violates raw-volume free disk reserve')


def parent_outcomes(parent, guard):
    if parent is None:
        return {}
    path = Path(parent['path']).parent.parent
    state = json.loads((path/'budget.json').read_text())
    if state['status'] != 'COMPLETE' or state['accepted_manifest_sha256'] != parent['sha256']:
        raise ValueError('parent budget is not accepted')
    proof = json.loads(logical._authenticate(state['reconciliation'], path.parent, guard).read_text())
    authenticated_parent = logical._pin(logical._authenticate(parent, path.parent, guard), guard)
    if proof['manifest'] != authenticated_parent or proof['status'] != 'PASS':
        raise ValueError('parent outcome proof differs')
    return proof['cumulative_outcomes']


def close_month(work, cleanup_pin, closed_at_epoch):
    """A resumed batch must not charge later months against an already closed month."""
    state = json.loads((Path(work)/'budget.json').read_text())
    if not (state['status'] == 'COMPLETE' and state.get('finalized') and state.get('public_cache_verified')):
        raise ValueError('month closure requires finalized, cache-verified acceptance')
    if state.get('month_closed_epoch') is not None:
        if state.get('cleanup') != cleanup_pin:
            raise ValueError('closed month cleanup receipt differs')
        return state['month_closed_epoch']
    amend(work, month_closed_epoch=closed_at_epoch, cleanup=cleanup_pin)
    return closed_at_epoch


def run_month(ledger, month, parent, *, raw=None):
    work = ledger.open_month(month)
    raw = Path(raw) if raw is not None else ROOT/f'data/raw/{month.replace("-", "")}-citibike-tripdata.zip'
    state = json.loads((work/'budget.json').read_text())
    if state.get('parent', parent) != parent:
        raise ValueError('monthly parent pin differs')
    amend(work, parent=parent)
    if (work/'resource_stop.json').exists():
        raise LimitExceeded('retained resource stop requires boundary review')
    if psutil.virtual_memory().available < ledger.grant['min_available_start']:
        raise LimitExceeded('available launch RAM below reserve')
    guard = BatchGuard(ledger, work, [raw, raw.with_suffix(raw.suffix+'.october.partial')])
    gate = dict(path=str((work/'budget.json').resolve()), authorization_sha256=ledger.authorization['sha256'])
    guard.start()
    try:
        if state['status'] == 'COMPLETE':
            ref = logical._pin(work/'accepted/manifest.json', guard.check)
            finish_acceptance(work, ref, guard)
            verify_source_cache(work, guard)
            return ref
        amend(work, status='PENDING')
        with timed_operation(work, 'parent_authentication'):
            parents = logical._chain(parent, guard.check) if parent else []
            counts = parent_outcomes(parent, guard.check)
        guard.begin_phase('metadata_and_acquisition', 1200, 'Bounded metadata and transfer', 1,
                          'Pinned complete archive or authenticated durable prefix')
        with timed_operation(work, 'official_metadata'):
            metadata = source_metadata(ledger, work, month, guard.check)
        head, observed = metadata['requests']
        remote = dict(url=head['url'], bytes=int(head['headers']['Content-Length']), etag=head['headers']['ETag'])
        preflight_transfer(ledger, work, raw, remote)
        if not (work/'transfer_complete.json').exists():
            guard.reserve_additional(remote['bytes']+16*1024**2)
        def charge_transfer(kind, count):
            if kind == 'archive_requests':
                preflight_transfer(ledger, work, raw, remote)
            ledger.charge(work, kind, count)
        with timed_operation(work, 'acquisition'):
            attempt_limit = ledger.archive_attempt_limit(month)
            request_options = {'max_attempts': attempt_limit} if attempt_limit != 3 else {}
            transfer = acquire.download(raw, work, remote, charge_transfer, guard.check,
                **request_options)
        validate_suffix(raw, observed, guard.check)
        amend(work, downloaded_payload_observed_bytes=observed['payload_bytes']+transfer['bytes'])
        limits = Limits(max_rows=ledger.grant['monthly_row_reservations'], max_seconds=ledger.grant['monthly_max_seconds'],
                        max_disk=ledger.grant['monthly_new_owned_bytes'])
        spec_path = work/'archive_spec.json'
        if not spec_path.exists():
            guard.begin_phase('member_byte_integrity', 300, 'All members hash/CRC/header before row decoding',
                              remote['bytes'], 'Pinned archive specification')
            with timed_operation(work, 'member_byte_integrity'):
                save_json(spec_path, fresh.inspect_source(raw, month, remote['url'], limits, guard.check,
                                                         observed_members=observed['members']))
        spec = ArchiveSpec.from_dict(json.loads(spec_path.read_text()))
        if spec.sha256 != transfer['sha256'] or spec.source_month != month:
            raise ValueError('archive specification differs from transferred source')
        first = parents[0]['total_rows']+1 if parents else 1
        guard.begin_phase('source_parse_or_cache', 1800, 'One initial parse only', remote['bytes'],
                          'Complete source proof only; uncheckpointed partials fail closed')
        with timed_operation(work, 'source_parse_or_cache'):
            proof = fresh.parse_source(work, spec, limits, guard, lambda n: ledger.charge(work, 'rows', n),
                                       first=first, budget_gate=gate)
        return finish_source(ledger, work, parent, proof, guard, parents, counts)
    except BaseException as exc:
        old = json.loads((work/'budget.json').read_text())
        failures = old.get('failures', [])+[dict(epoch=time.time(), type=type(exc).__name__, error=str(exc))]
        amend(work, failures=failures, resources=guard.measurements(),
              status='COMPLETE' if old['status'] == 'COMPLETE' else 'BLOCKED')
        raise
    finally:
        guard.stop()


def finish_source(ledger, work, parent, proof, guard, parents, counts):
    """Admit an authenticated retained source without acquisition or CSV parsing."""
    source = json.loads(Path(proof['path']).read_text())
    first = parents[0]['total_rows']+1 if parents else 1
    amend(work, source_csv_rows_parsed=sum(m['parsed_rows'] for m in source['members']))
    ordered_path = work/'ordered_source_proof.json'
    guard.begin_phase('logical_ordering', 600, 'Prove exact retained-source ordinals',
                      source['members'], 'Authenticated reader descriptor; no source CSV reparse')
    with timed_operation(work, 'logical_ordering'):
        if not ordered_path.exists():
            reader = logical.prepare_reader(work, source, guard, first=first)
            save_json(ordered_path, dict(source, logical_reader=reader, original_source_proof=proof))
        ordered = logical._pin(ordered_path, guard.check)
    state = json.loads((work/'budget.json').read_text())
    if not (work/'identity_descriptor.json').exists():
        if state['initial_identity_build_reserved']:
            raise ValueError('initial identity build already consumed; no automatic replacement')
        amend(work, initial_identity_build_reserved=True)
    with timed_operation(work, 'identity_and_independent_verification'):
        ref = logical.publish_collection(work, ordered, guard, parent=parent,
                                         identity_bytes=ledger.grant['identity_bytes'])
    result_path = work/'reconciliation.json'
    if not result_path.exists():
        guard.begin_phase('endpoint_reconciliation', 1200, 'Exact new and affected-parent decisions',
                          source['members'], 'Pinned complete reconciliation')
        with timed_operation(work, 'endpoint_reconciliation'):
            manifest = json.loads(Path(ref['path']).read_text())
            result = fresh.reconcile_month(manifest, parents, work, guard, counts)
            save_json(result_path, dict(result, manifest=ref, verifier_sha256=digest(Path(fresh.__file__), guard.check)))
    result = json.loads(result_path.read_text())
    if result['manifest'] != ref or result['verifier_sha256'] != digest(Path(fresh.__file__), guard.check):
        raise ValueError('reconciliation checkpoint dependency differs')
    with timed_operation(work, 'candidate_cache_zero_source_reparse'):
        if logical.publish_collection(work, ordered, guard, parent=parent,
                identity_bytes=ledger.grant['identity_bytes']) != ref:
            raise ValueError('candidate cache differs')
        verify_source_cache(work, guard)
    amend(work, status='COMPLETE', accepted_manifest_sha256=ref['sha256'], cache_reuse_verified=True,
          reconciliation=logical._pin(result_path, guard.check))
    finish_acceptance(work, ref, guard)
    return ref


def operational_dependencies(work):
    """Only schema-identified scope directories are omitted; unknown inputs stay protected."""
    work = Path(work).resolve()
    dependencies = set()
    synthetic = []
    registration_path = work/'scratch_registration.json'
    if registration_path.exists():
        registration = json.loads(registration_path.read_text())
        if registration['boundary'] != str(work):
            raise ValueError('scratch registration boundary differs')
        for namespace in registration['namespaces']:
            base = logical._safe(work/namespace['path'], work)
            if base == work:
                raise ValueError('scratch namespace cannot own the operational root')
            if namespace['kind'] == 'SYNTHETIC_TEST_BULK':
                synthetic.append(base)
    for path in work.rglob('*.json'):
        relative = path.relative_to(work)
        if (relative.parts[0] in {'tests', 'executed'} or path.name == 'scratch_registration.json'
                or any(path.is_relative_to(base) for base in synthetic)
                or path.name.startswith(('cleanup_plan', 'cleanup_result', 'retired_synthetic'))):
            continue
        logical._safe(path, work)
        value = json.loads(path.read_text())
        if path.name == 'writer_identity.json' and value.get('work') == str(work):
            value = {k: v for k, v in value.items() if k != 'work'}
        if value.get('format') == logical.FORMAT and value.get('root') == str(work.parent):
            value = {k: v for k, v in value.items() if k != 'root'}
        dependencies.update(cleanup_dependencies(value, path.parent))
    return dependencies


def reconcile_cleanup_journal(path):
    pending, outcomes = {}, {}
    if Path(path).exists():
        for line in Path(path).read_text().splitlines():
            row = json.loads(line)
            key = row['path']
            if row['status'] == 'DELETE_INTENT':
                if key in pending or key in outcomes:
                    raise ValueError('duplicate deletion intent')
                pending[key] = row
            elif row['status'] in {'DELETED', 'ABSENT_NO_ACTION'}:
                if key in outcomes or (row['status'] == 'DELETED' and key not in pending):
                    raise ValueError('unexpected deletion outcome')
                intent = pending.pop(key, None)
                if intent and row['deleted_bytes'] != intent['bytes']:
                    raise ValueError('deletion bytes differ from intent')
                outcomes[key] = row
            else:
                raise ValueError('unknown deletion event')
    if pending:
        raise ValueError('unresolved cleanup intent; preserve evidence and do not retry')
    return dict(deleted_files=sum(r['status'] == 'DELETED' for r in outcomes.values()),
                deleted_bytes=sum(r['deleted_bytes'] for r in outcomes.values()))


def cleanup_owned(ledger, owner, ref, guard):
    owner = Path(owner).resolve()
    result_path = owner/'cleanup_result.json'
    journal = owner/'cleanup_events.jsonl'
    def idle():
        if (owner.parent/'source_once_writer.lock').exists():
            return False
        ours = {os.getpid(), *[p.pid for p in psutil.Process().parents()]}
        for process in psutil.process_iter(['pid', 'name', 'cmdline']):
            if process.info['pid'] in ours:
                continue
            if (process.info['name'] or '').lower().startswith('python'):
                command = ' '.join(process.info['cmdline'] or [])
                if str(owner).lower() in command.lower() or 'scripts.stage1_batch1' in command:
                    return False
        return True
    if not idle():
        raise ValueError('active or uncertain writer prevents cleanup')
    logical._chain(ref, guard.check)
    rows_before = ledger.totals()['reserved_rows']
    accepted_work = Path(ref['path']).parent.parent
    verify_source_cache(accepted_work, guard)
    totals = reconcile_cleanup_journal(journal)
    if result_path.exists():
        result = json.loads(result_path.read_text())
        if result['accepted'] != ref or any(result[k] != totals[k] for k in totals):
            raise ValueError('cleanup result and journal differ')
        return result
    registration_path = owner/'scratch_registration.json'
    registration = json.loads(registration_path.read_text())
    if registration['boundary'] != str(owner):
        raise ValueError('scratch registration boundary differs')
    dependencies = operational_dependencies(owner)
    for manifest in logical._chain(ref, guard.check):
        # The root is a format-defined scope, while all actual descriptor pins remain inputs.
        dependencies.update(cleanup_dependencies({k: v for k, v in manifest.items() if k != 'root'}, owner.parent))
    plan_path = owner/'cleanup_plan.json'
    if plan_path.exists():
        anchor_path = owner/'cleanup_plan_pin.json'
        if not anchor_path.exists() or logical._pin(plan_path, guard.check) != json.loads(anchor_path.read_text()):
            raise ValueError('cleanup plan lacks durable authentication')
        plan = json.loads(plan_path.read_text())
        if plan['accepted'] != ref or plan['registration'] != logical._pin(registration_path, guard.check):
            raise ValueError('cleanup recovery inputs differ')
        rows = plan['files']
    else:
        rows = plan_files(owner, registration, dependencies, registration_path.stat().st_mtime_ns, guard.check)
        save_json(plan_path, dict(accepted=ref, registration=logical._pin(registration_path, guard.check),
            dependencies_checked=len(dependencies), files=rows))
        save_json(owner/'cleanup_plan_pin.json', logical._pin(plan_path, guard.check))
    finished = set()
    if journal.exists():
        finished = {json.loads(line)['path'] for line in journal.read_text().splitlines()
                    if json.loads(line)['status'] in {'DELETED', 'ABSENT_NO_ACTION'}}
    for row in rows:
        if row['path'] in finished:
            continue
        path = Path(row['path'])
        if any(path == p or path.is_relative_to(p) for p in dependencies):
            raise ValueError('cleanup dependency changed after planning')
        guard.check()
        delete_exact(owner, row, journal, idle=idle)
    totals = reconcile_cleanup_journal(journal)
    logical._chain(ref, guard.check)
    verify_source_cache(accepted_work, guard)
    probes = []
    for manifest in logical._chain(ref, guard.check):
        pin = logical._pin(Path(manifest['source_proof']['path']).parent/'accepted/manifest.json', guard.check)
        probe = next(logical.read_collection(pin, guard.check), None)
        probes.append(dict(manifest=pin, representative_reader_access=probe is not None))
    if ledger.totals()['reserved_rows'] != rows_before:
        raise ValueError('cleanup/cache verification changed CSV reservations')
    result = dict(status='PASS_REGISTERED_SCRATCH_CLEANUP', accepted=ref, **totals,
        cache_verified_zero_source_reparse=True, reader_probes=probes, resources=guard.measurements(),
        scope='Registered disposable exact files only; unclassified and required artifacts retained')
    save_json(result_path, result)
    return result


def register_month(work):
    path = Path(work)/'scratch_registration.json'
    if not path.exists():
        save_json(path, dict(boundary=str(Path(work).resolve()), namespaces=[
            dict(path='duckdb_tmp', kind='DUCKDB_SPILL', allowed_extensions=['.tmp', '.pending'])]))


def activate_recovery_namespace(ledger, month, inputs):
    """Pin setup before activation; never overwrite a consumed replacement allowance."""
    recovery, authorization, active = ledger.month_recoveries[month]
    old, new = Path(recovery['original_work']), Path(recovery['replacement_work'])
    setup = dict(authorization=authorization, authenticated_inputs=inputs)
    def once(path, value):
        if path.exists():
            if json.loads(path.read_text()) != value:
                raise ValueError('recovery setup checkpoint differs')
        else:
            save_json(path, value)
    if active:
        if json.loads((new/'recovery_inputs.json').read_text()) != setup:
            raise ValueError('recovery activation inputs differ')
        return new
    new.mkdir(exist_ok=True)
    if any(new.iterdir()) and not (new/'recovery_inputs.json').exists():
        raise ValueError('unanchored recovery namespace; preserve evidence')
    once(new/'recovery_inputs.json', setup)
    for name, expected in inputs.items():
        logical._authenticate(expected, ledger.work.parent, lambda: None)
    for name in ('archive_spec.json', 'official-metadata.json'):
        once(new/name, json.loads((old/name).read_text()))
    state = json.loads((old/'budget.json').read_text())
    once(new/'budget.json', dict(state, status='PENDING', initial_identity_build_reserved=False,
        prior_failed_budget=recovery['original_budget'], recovery_authorization=authorization,
        prior_failed_resources=state.get('resources'), new_source_csv_rows_parsed=0,
        monthly_slice_seconds=recovery['deadline_epoch']-state['month_start_epoch'],
        metadata_pin=logical._pin(new/'official-metadata.json', lambda: None)))
    source = json.loads((old/'source_proof.json').read_text())
    source = dict(source, recovery_original_source_proof=inputs['source_proof.json'],
        budget_gate=dict(source['budget_gate'], path=str(new/'budget.json')))
    once(new/'source_proof.json', source)
    ordered = json.loads((old/'ordered_source_proof.json').read_text())
    once(new/'ordered_source_proof.json', dict(source, logical_reader=ordered['logical_reader'],
        original_source_proof=logical._pin(new/'source_proof.json', lambda: None),
        recovery_original_ordered_proof=inputs['ordered_source_proof.json']))
    # This grant does not extend deletion authority into the replacement namespace.
    once(new/'scratch_registration.json', dict(boundary=str(new), namespaces=[]))
    once(ledger.work/f'month_recovery_activation_{month.replace("-", "")}_v1.json',
         dict(authorization=authorization))
    return new


def take_batch_lock(ledger):
    """A dead authenticated owner may hand off its lock, never erase its evidence."""
    lock = ledger.work/'batch_writer.lock'
    if lock.exists():
        try:
            owner = json.loads(lock.read_text())
            if owner['authorization'] != ledger.authorization:
                raise ValueError('unknown batch lock authority')
            pid, created = owner['pid'], owner['created']
        except (KeyError, json.JSONDecodeError) as exc:
            raise ValueError('unknown batch lock owner') from exc
        try:
            if psutil.Process(pid).create_time() == created:
                raise ValueError('active batch worker; no restart')
        except psutil.NoSuchProcess:
            pass
        lock.rename(ledger.work/f'batch_writer_recovered_{time.time_ns()}.json')
    with lock.open('x') as stream:
        json.dump(dict(pid=os.getpid(), created=psutil.Process().create_time(), authorization=ledger.authorization), stream)
        stream.flush()
        os.fsync(stream.fileno())
    return lock


def verify_capsule(work, root, preflight_name='execution_preflight.json'):
    preflight_path = logical._safe(work/preflight_name, work)
    preflight = json.loads(preflight_path.read_text())
    capsule_path = logical._safe(preflight['executed_code']['path'], work)
    if logical._pin(capsule_path, lambda: None) != preflight['executed_code']:
        raise ValueError('executed-code capsule differs from preflight')
    capsule = json.loads(capsule_path.read_text())
    for relative, record in capsule['files'].items():
        path = logical._safe(root/relative, root)
        if digest(path, lambda: None) != record['sha256']:
            raise ValueError(f'executed source revision differs: {relative}')
    return preflight


def require_open_batch(ledger):
    if (ledger.work/'result.json').exists():
        raise ValueError('closed batch requires final handoff, not another execution allowance')


def closed_month_receipt(ledger, month, parent):
    """Reuse closed monthly evidence without rerunning its completed closeout."""
    work = ledger.month_path(month)
    state = json.loads((work/'budget.json').read_text())
    if state.get('month_closed_epoch') is None:
        return None
    ref = logical._pin(work/'accepted/manifest.json', lambda: None)
    cleanup = json.loads((work/'cleanup_result.json').read_text())
    receipt = json.loads((work/'month_handoff.json').read_text())
    if (state['status'] != 'COMPLETE' or not state.get('finalized')
            or not state.get('public_cache_verified') or not state.get('cache_reuse_verified')
            or state.get('parent') != parent or state.get('accepted_manifest_sha256') != ref['sha256']
            or logical._pin(work/'cleanup_result.json', lambda: None) != state.get('cleanup')
            or cleanup.get('accepted') != ref or not cleanup.get('cache_verified_zero_source_reparse')
            or receipt.get('accepted') != ref or receipt.get('month') != month):
        raise ValueError('closed month evidence differs; refuse repeated admission')
    return receipt


def verify_inherited_accounting(ledger, parent):
    """A new grant inherits the predecessor aggregate, not its last month's debt."""
    grant = ledger.grant
    original = json.loads((Path(parent['path']).parents[1]/'budget.json').read_text())
    if original['status'] != 'COMPLETE':
        raise ValueError('inherited closed accounting differs')
    if 'predecessor_accounting' not in grant:
        total = original['reserved_rows']+original['cumulative_inherited_rows']
    else:
        previous_work = logical._safe(ROOT/grant['predecessor_accounting'], ROOT)
        previous = BatchLedger(previous_work, json.loads((previous_work/'authorization.json').read_text()))
        result = json.loads((previous_work/'result.json').read_text())
        totals = previous.totals()
        current = logical._pin(Path(parent['path']), lambda: None)
        if (set(parent)-set(current) or any(current[k] != v for k, v in parent.items())
                or result['final_manifest'] != current or any(result[k] != v for k, v in totals.items())
                or not original.get('finalized') or not original.get('public_cache_verified')
                or original.get('accepted_manifest_sha256') != parent['sha256']):
            raise ValueError('predecessor accounting or parent differs')
        total = totals['cumulative_reserved_rows']
    if total != grant['inherited_row_reservations']:
        raise ValueError('inherited closed accounting differs')


def execute(preflight_name='execution_preflight.json', authorization=None):
    grant = json.loads(Path(authorization or AUTH).read_text())
    work_root = logical._safe(ROOT/grant['work_relative_path'], ROOT/'data/v2/stage1') if 'work_relative_path' in grant else WORK
    ledger = BatchLedger(work_root, grant)
    require_open_batch(ledger)
    preflight = verify_capsule(work_root, ROOT, preflight_name)
    if psutil.virtual_memory().available < grant['min_available_start']:
        raise LimitExceeded('available launch RAM below approved reserve')
    parent = dict(path=str(ROOT/grant['parent_manifest']), sha256=grant['parent_sha256'])
    if digest(Path(parent['path']), lambda: None) != parent['sha256']:
        raise ValueError('accepted parent differs')
    verify_inherited_accounting(ledger, parent)
    lock = take_batch_lock(ledger)
    save_json(work_root/f'launch-{time.time_ns()}.json', dict(pid=os.getpid(),
        created=psutil.Process().create_time(), executed_code=preflight['executed_code'],
        authorization=ledger.authorization, batch_start_epoch=grant['task_start_epoch']))
    receipts = []
    try:
        for month in grant['months']:
            work = ledger.open_month(month)
            closed = closed_month_receipt(ledger, month, parent)
            if closed is not None:
                parent = closed['accepted']
                receipts.append(closed)
                continue
            register_month(work)
            parent = run_month(ledger, month, parent)
            raw = ROOT/f'data/raw/{month.replace("-", "")}-citibike-tripdata.zip'
            guard = BatchGuard(ledger, work, [raw, raw.with_suffix(raw.suffix+'.october.partial')])
            guard.start()
            try:
                guard.begin_phase('monthly_registered_cleanup_and_closeout', 900,
                    'Closed collection writers; exact-file dependency checks and post-cleanup caches', 1,
                    'Authenticated plan and reconciled intent/outcome journal')
                with timed_operation(work, 'registered_cleanup_and_closeout'):
                    cleanup = cleanup_owned(ledger, work, parent, guard)
                close_month(work, logical._pin(work/'cleanup_result.json', guard.check), time.time())
                receipt = dict(month=month, accepted=parent, cleanup=cleanup,
                               totals=ledger.totals(), resources=guard.measurements())
                save_json(work/'month_handoff.json', receipt)
                receipts.append(receipt)
                save_json(work_root/'progress.json', dict(status='IN_PROGRESS', completed=receipts,
                          batch_elapsed_seconds=time.time()-grant['task_start_epoch'], **ledger.totals()))
            finally:
                guard.stop()
        guard = BatchGuard(ledger, work_root, [])
        guard.start()
        try:
            cleanup = cleanup_owned(ledger, work_root, parent, guard)
            status = 'MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF' if authorization else 'FOUR_MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF'
            save_json(work_root/'result.json', dict(status=status,
                      completed=receipts, final_manifest=parent, cleanup=cleanup, **ledger.totals(),
                      elapsed_seconds=time.time()-grant['task_start_epoch']))
            print(json.dumps(dict(status=status, parent=parent)), flush=True)
        finally:
            guard.stop()
    except BaseException as exc:
        failure = dict(epoch=time.time(), type=type(exc).__name__, error=str(exc), totals=ledger.totals())
        append_event(work_root/'failures.jsonl', failure)
        print(json.dumps(dict(status='STOPPED_BOUNDARY', **failure)), flush=True)
        raise
    finally:
        # Preserve the writer evidence instead of deleting a lock or resetting lineage.
        retired = work_root/f'batch_writer_closed_{time.time_ns()}.json'
        lock.rename(retired)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', required=True, action='store_true')
    parser.add_argument('--preflight', default='execution_preflight.json')
    parser.add_argument('--authorization', type=Path)
    args = parser.parse_args()
    execute(args.preflight, args.authorization)
