"""Read-only admission receipt checks; canonical payload verification is reused."""

import hashlib
import json
from pathlib import Path
import re
import time

from src.v2.data.collections import FORMAT, _safe
from src.v2.data.ingest import POLICIES


def verify_receipts(manifest_path, manifest_sha256, evidence_path, evidence_sha256, root):
    """Authenticate bounded JSON proofs and check payload metadata without scanning rows."""
    started = time.monotonic()
    private = (Path(root) / 'data/v2/stage1').resolve()
    public = (Path(root) / 'artifacts/v2/ingest').resolve()
    json_bytes = 0

    def read(path, boundary, expected=None):
        nonlocal json_bytes
        if time.monotonic() - started > 30:
            raise ValueError('receipt verification exceeded 30-second metadata limit')
        path = _safe(path, boundary)
        size = path.stat().st_size
        if path.suffix != '.json' or size > 8 * 1024**2 or json_bytes + size > 32 * 1024**2:
            raise ValueError('receipt exceeds bounded JSON scope')
        with path.open('rb') as stream:
            raw = stream.read(8 * 1024**2 + 1)
        if len(raw) != size:
            raise ValueError('receipt changed while reading')
        json_bytes += len(raw)
        if expected and (hashlib.sha256(raw).hexdigest() != expected['sha256']
                or ('bytes' in expected and len(raw) != expected['bytes'])):
            raise ValueError('pinned receipt size/hash differs')
        return json.loads(raw)

    for value in (manifest_sha256, evidence_sha256):
        if not re.fullmatch('[0-9a-f]{64}', value or ''):
            raise ValueError('explicit SHA-256 pins are required')
    reference = dict(path=str(_safe(manifest_path, private)), sha256=manifest_sha256)
    evidence = read(evidence_path, public, dict(sha256=evidence_sha256))
    if (evidence.get('status') not in {'BATCH_1_PASS_SOURCE_SNAPSHOT_ONLY',
            'BATCH_2_PASS_SOURCE_SNAPSHOT_ONLY', 'BATCH_3_PASS_SOURCE_SNAPSHOT_ONLY'}
            or any(evidence['final_manifest'].get(k) != value for k, value in reference.items())):
        raise ValueError('evidence does not admit this collection')
    auth_pin = evidence['post_test_authentication']['proof']
    auth = read(auth_pin['path'], private, auth_pin)
    if (auth['status'] != 'PASS' or auth['manifest'] != evidence['final_manifest']
            or auth['source_csv_rows_parsed'] != 0
            or auth['before'] != auth['after'] or auth['after'] != evidence['totals']):
        raise ValueError('prior authentication scope or accounting differs')
    authenticated_at_ns = Path(auth_pin['path']).stat().st_mtime_ns
    months, seen, row_counts, total, payloads = [], set(), [], None, 0
    reference = evidence['final_manifest']
    while reference:
        path = _safe(reference['path'], private)
        if path in seen or len(seen) >= 24 or path.name != 'manifest.json' or path.parent.name != 'accepted':
            raise ValueError('invalid or cyclic accepted collection chain')
        seen.add(path)
        item = read(path, private, reference)
        state = read(path.parent.parent / 'accounting.json', private)
        if (item['format'] != FORMAT or item['root'] != str(private) or item['policies'] != POLICIES
                or state['status'] != 'COMPLETE' or state['accepted_manifest_sha256'] != reference['sha256']):
            raise ValueError('collection policy or acceptance anchor differs')
        if item.get('budget_gate'):
            gate = item['budget_gate']
            budget_path = _safe(gate['path'], private)
            budget = read(budget_path, private)
            if (budget_path.parent != path.parent.parent or budget['status'] != 'COMPLETE'
                    or budget['accepted_manifest_sha256'] != reference['sha256']
                    or budget['authorization_sha256'] != gate['authorization_sha256']
                    or (budget_path.parent / 'resource_stop.json').exists()):
                raise ValueError('collection budget is not accepted')
        proof = read(item['source_proof']['path'], private, item['source_proof'])
        if (not proof['source_snapshot_complete'] or proof['source_month'] != item['source_month']
                or proof['canonical_inputs'] != item['objects']
                or proof.get('budget_gate') != item.get('budget_gate')
                or proof.get('logical_reader') != item.get('logical_reader')
                or not proof['members'] or not all(m['eof'] and m['crc_status'] == 'PASS' for m in proof['members'])):
            raise ValueError('source completeness or object binding differs')
        if item.get('logical_reader'):
            read(item['logical_reader']['path'], private, item['logical_reader'])
        objects = [item['identity'], *item['objects']]
        if len(objects) > 256:
            raise ValueError('too many monthly object descriptors')
        for descriptor in objects:
            payload = _safe(descriptor['path'], private)
            stat = payload.stat()
            # This route reuses prior byte authentication; changed payloads require new authority.
            if (not payload.is_file() or stat.st_size != descriptor['bytes']
                    or stat.st_mtime_ns > authenticated_at_ns):
                raise ValueError('payload changed since prior authentication; fresh verification required')
            payloads += 1
        monthly = sum(m['parsed_rows'] for m in proof['members'])
        if total is None:
            total = item['total_rows']
        row_counts.append((item['total_rows'], monthly))
        months.append(item['source_month'])
        reference = item['parent']
    if (len(months) != len(set(months)) or len(months) != evidence['accepted_unique_months']
            or len(months) != auth['authenticated_generations'] or total != evidence['cumulative_rows']
            or sum(evidence['cumulative_outcomes'].values()) != total
            or any(cumulative != monthly + (row_counts[i+1][0] if i+1 < len(row_counts) else 0)
                   for i, (cumulative, monthly) in enumerate(row_counts))):
        raise ValueError('collection population does not reconcile')
    return dict(status='PASS_REUSED_COLLECTION_RECEIPTS', data_scope='SOURCE_SNAPSHOT_ONLY',
        accepted_manifest=evidence['final_manifest'], accepted_unique_months=len(months),
        source_months=sorted(months), source_occurrences=total,
        outcomes=evidence['cumulative_outcomes'], payload_descriptors_checked=payloads,
        payload_bytes_rehashed=0, source_csv_rows_parsed=0,
        verification_scope='Authenticated JSON proofs and payload metadata; prior payload-byte and exact-row proofs reused',
        historical_station_validity='NOT_VERIFIED', calendar_window_complete='NOT_VERIFIED',
        production_eligible_counts='NULL', provider_timezone_verified=False)
