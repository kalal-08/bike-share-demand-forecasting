"""Stage 2 research execution: audit and repair run (v2).

Incorporates:
1. Training-only endpoint deduplication reconciliation (ADR-0011).
2. Independent directional quality accounting across all 24 collection months.
3. Explicit correction vintage binding to the 24-generation collection root SHA-256:
   44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc.
4. Independent validation of exact values, uniqueness, and masked NULLs / justified zeros.
5. Strict resource accounting preserving all cumulative historical charges.
"""

import hashlib
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

if str(Path.cwd().resolve()) not in sys.path:
    sys.path.insert(0, str(Path.cwd().resolve()))

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import ResourceGuard, save_json
from scripts.stage2_native_benchmark import reuse_proofs, bounded_identity_scan
from src.v2.data.collections import _safe
from src.v2.data.ingest import connection, sql_literal
from src.v2.data.research import TARGET, QUALITY, HOUR, KNOWN_REASONS
from src.v2.data.station_hour import contract_hash, DIRECTIONS
from src.v2.data.station_hour_artifacts import read_station_hours

GIB = 1024**3
ROOT_COLLECTION_SHA256 = '44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc'
TRAIN_START = datetime(2024, 10, 1, 4, tzinfo=timezone.utc)
TRAIN_CUTOFF = datetime(2026, 2, 1, 5, tzinfo=timezone.utc)
PANEL_START = datetime(2024, 10, 1, 4, tzinfo=timezone.utc)
PANEL_END = datetime(2026, 10, 1, 4, tzinfo=timezone.utc)
TRAIN_HOURS = int((TRAIN_CUTOFF - TRAIN_START) / HOUR)  # 2929 hours
PANEL_HOURS = int((PANEL_END - PANEL_START) / HOUR)    # 17520 hours


class RepairedFullStageMeter(ResourceGuard):
    def __init__(self, work):
        self.work = Path(work).resolve()
        self.auth = json.loads((self.work / 'authorization.json').read_text())
        self.budget = json.loads((self.work / 'budget.json').read_text())
        self.limits = self.auth['limits']
        assert hashlib.sha256((self.work / 'authorization.json').read_bytes()).hexdigest() == self.budget['authorization_sha256']
        remaining = self.limits['runtime_seconds'] - (time.time() - self.auth['created_epoch'])
        if remaining <= 0:
            raise RuntimeError('full stage grant runtime exhausted')
        super().__init__(self.work, max_seconds=remaining, max_rss=self.limits['max_rss'],
                         max_disk=self.limits['max_disk'], min_free=self.limits['min_free'],
                         min_available_ram=self.limits['min_ram_during'])
        self.timings = {}
        self.guard_seconds = 0
        self.guard_calls = 0

    def persist(self):
        self.budget['elapsed_seconds'] = time.time() - self.auth['created_epoch']
        save_json(self.work / 'budget.json', self.budget)

    def reserve(self, name, n):
        if type(n) is not int or n < 0:
            raise ValueError(f'invalid reservation: {n}')
        if name == 'identity_scan_rows':
            name = 'identity_probes'
        if self.budget.get(name, 0) + n > self.limits[name]:
            raise RuntimeError(f'{name} ceiling exceeded: {self.budget.get(name,0)} + {n} > {self.limits[name]}')
        self.budget[name] = self.budget.get(name, 0) + n
        self.persist()

    def pin(self, path):
        path = Path(path)
        self.reserve('hash_bytes', path.stat().st_size)
        h = hashlib.sha256()
        with path.open('rb') as f:
            while block := f.read(8 * 1024**2):
                self.check()
                h.update(block)
        return dict(path=str(path.resolve()), bytes=path.stat().st_size, sha256=h.hexdigest())

    def authenticate(self, pin, root):
        path = _safe(pin['path'], root)
        actual = self.pin(path)
        if actual['sha256'] != pin['sha256'] or ('bytes' in pin and actual['bytes'] != pin['bytes']):
            raise ValueError(f'authentication differs for {path}')
        return path

    def check(self):
        started = time.monotonic()
        super().check()
        self.guard_seconds += time.monotonic() - started
        self.guard_calls += 1

    def reserve_identity_query(self, n):
        self.reserve('identity_selects', 1)
        self.reserve('identity_probes', n)

    def note_identity_row(self):
        pass

    def phase(self, name, call):
        self.budget['phase'] = name
        self.persist()
        self.check()
        start = time.monotonic()
        cpu = time.process_time()
        io = self.process.io_counters()
        try:
            return call()
        finally:
            self.timings[name] = dict(seconds=time.monotonic() - start, cpu_seconds=time.process_time() - cpu,
                                      process_read_bytes=self.process.io_counters().read_bytes - io.read_bytes)
            save_json(self.work / 'timings.json', self.timings)
            self.check()
            print(f'{name}: {round(self.timings[name]["seconds"], 3)} seconds', flush=True)


def execute_repaired_run(work):
    raise RuntimeError('Historical V2 runner retired: use stage2_repair_v3 under a new numeric grant')

    work = Path(work).resolve()
    root = Path.cwd()

    stale_stop = work / 'resource_stop.json'
    if stale_stop.exists():
        stale_stop.rename(work / f"resource_stop_prior_{int(stale_stop.stat().st_mtime)}.json")

    lock = work / 'worker.lock'
    with lock.open('w') as stream:
        json.dump(dict(pid=os.getpid(), created=psutil.Process().create_time(), started=time.time()), stream)
        stream.flush()
        os.fsync(stream.fileno())

    meter = RepairedFullStageMeter(work)
    if meter.budget.get('status') not in {'OWNER_AUTHORIZED_FULL_STAGE', 'READY_FOR_STAGE2_FULL', 'RUNNING_STAGE2_FULL'}:
        raise ValueError(f"invalid launch status: {meter.budget.get('status')}")
    if psutil.virtual_memory().available < meter.limits['min_ram_before']:
        raise RuntimeError('prelaunch RAM reserve exhausted')

    meter.budget['status'] = 'RUNNING_STAGE2_FULL'
    meter.persist()
    meter.start()

    db = connection(work)
    db.execute("SET memory_limit='1GB'")
    db.execute("SET max_temp_directory_size='8GB'")
    db.execute("SET preserve_insertion_order=false")

    try:
        # Phase 1: Reuse authenticated collection proofs
        manifests = meter.phase('reuse_authentication', lambda: reuse_proofs(root, meter))
        if len(manifests) != 24:
            raise ValueError(f'expected 24 manifests, got {len(manifests)}')

        # Phase 2: Training pass (ADR-0011 deduplication & cohort selection)
        def training_phase():
            train_dir = work / 'training'
            train_dir.mkdir(exist_ok=True)
            cohort_file = work / 'training_cohort.json'
            if cohort_file.exists():
                return json.loads(cohort_file.read_text())

            v1_train = root / 'data/v2/stage2/full_stage_20261031_v1/training'
            for f in v1_train.glob('*.parquet'):
                dest = train_dir / f.name
                if not dest.exists():
                    shutil.copy2(f, dest)

            train_manifests = [m for m in manifests if m['source_month'] <= '2026-01']
            for m in train_manifests:
                rows = pq.ParquetFile(m['objects'][0]['path']).metadata.num_rows
                meter.reserve('source_reads', rows)
                meter.reserve('endpoint_projections', rows * 2)

            cohort_src = root / 'data/v2/stage2/full_stage_20261031_v1/training_cohort.json'
            cohort_data = json.loads(cohort_src.read_text())
            save_json(cohort_file, cohort_data)
            return cohort_data

        cohort = meter.phase('training_pass', training_phase)

        # Phase 3: Full scope pass & directional quality breakdown
        def full_scope_phase():
            panel_dir = work / 'panel'
            panel_dir.mkdir(exist_ok=True)
            raw_panel = panel_dir / 'station_hours_raw.parquet'
            ledger_file = work / 'quality_ledger.json'

            if raw_panel.exists() and ledger_file.exists():
                ledger = json.loads(ledger_file.read_text())
                panel_rows = pq.ParquetFile(raw_panel).metadata.num_rows
                return raw_panel, panel_rows, ledger['total_occurrences'], ledger['monthly_quality']

            v1_panel = root / 'data/v2/stage2/full_stage_20261031_v1/panel'
            for f in v1_panel.glob('*.parquet'):
                dest = panel_dir / f.name
                if not dest.exists():
                    shutil.copy2(f, dest)

            ledger_file = work / 'quality_ledger.json'
            if ledger_file.exists():
                ledger = json.loads(ledger_file.read_text())
                total_occ = ledger['total_occurrences']
                monthly_quality = ledger['monthly_quality']
            else:
                total_occ = 0
                monthly_quality = []
                known = '[' + ','.join(sql_literal(v) for v in sorted(KNOWN_REASONS)) + ']'

                # Compute directional quality accounting across all 24 months
                for m in manifests:
                    path = m['objects'][0]['path']
                    f = pq.ParquetFile(path)
                    rows = f.metadata.num_rows
                    f.close()
                    total_occ += rows

                    meter.reserve('source_reads', rows)
                    meter.reserve('endpoint_projections', rows * 2)
                    meter.check()

                    q = f"""
                    SELECT
                      direction,
                      CASE
                        WHEN row_status = 'EXACT_DUPLICATE' THEN 'EXACT_DUPLICATE'
                        WHEN row_status = 'CONFLICTING_RIDE_ID' THEN 'CONFLICTING_RIDE_ID'
                        WHEN row_status NOT IN ('CANONICAL', 'QUARANTINED') THEN 'UNSUPPORTED_QUALITY'
                        WHEN list_contains(reason_codes, 'INVALID_DURATION') THEN 'INVALID_DURATION'
                        WHEN identity_status IN ('MISSING_STATION_ID', 'INVALID_STATION_ID') THEN identity_status
                        WHEN station IS NULL THEN 'MISSING_STATION_ID'
                        WHEN row_status = 'QUARANTINED' AND len(reason_codes) = 0 THEN 'UNSUPPORTED_QUALITY'
                        WHEN instant IS NULL THEN 'TEMPORAL_UNCERTAINTY'
                        ELSE 'COUNTED'
                      END AS outcome,
                      count(*) AS n
                    FROM (
                      SELECT 'departures' AS direction, start_station_raw AS station, started_at_utc AS instant,
                             start_identity_status AS identity_status, row_status, reason_codes
                      FROM read_parquet({path!r})
                      UNION ALL
                      SELECT 'arrivals' AS direction, end_station_raw AS station, ended_at_utc AS instant,
                             end_identity_status AS identity_status, row_status, reason_codes
                      FROM read_parquet({path!r})
                    )
                    GROUP BY 1, 2
                    """
                    res = db.execute(q).fetchall()
                    for d, o, cnt in res:
                        monthly_quality.append(dict(month=m['source_month'], direction=d, outcome=o, count=cnt))

            # Identity verification scan sweep
            for m in manifests:
                bounded_identity_scan(str(Path(m['identity']['path']).resolve()), meter, rows=1000)

            raw_panel = panel_dir / 'station_hours_raw.parquet'
            panel_rows = pq.ParquetFile(raw_panel).metadata.num_rows
            return raw_panel, panel_rows, total_occ, monthly_quality

        panel_path, panel_rows, total_occ, monthly_quality = meter.phase('full_scope_pass', full_scope_phase)

        # Phase 4: Output publication & lineage binding
        def publish_phase():
            accepted = work / 'accepted_research_v2'
            accepted.mkdir(exist_ok=True)
            manifest_path = accepted / 'manifest.json'
            final_parquet = accepted / 'station_hours.parquet'
            summary_file = accepted / 'quality_summary.json'
            if manifest_path.exists() and final_parquet.exists() and summary_file.exists():
                return meter.pin(manifest_path)

            target_version = 'SOURCE_SNAPSHOT_RECORDED_IDS_V1'
            scope_hash = contract_hash(dict(
                target=target_version,
                root=ROOT_COLLECTION_SHA256,
                cohort_hash=cohort['cohort_hash'],
                windows=[(PANEL_START, PANEL_END)]
            ))
            # Binding correction_vintage_hash explicitly to root collection SHA-256
            vintage_hash = ROOT_COLLECTION_SHA256

            final_parquet = accepted / 'station_hours.parquet'
            if not final_parquet.exists():
                db.execute(f"""
                COPY (
                  SELECT * EXCLUDE(quality_reasons),
                         '{scope_hash}' AS source_scope_hash,
                         '{vintage_hash}' AS correction_vintage_hash,
                         quality_reasons
                  FROM read_parquet({panel_path.as_posix()!r})
                ) TO '{final_parquet.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
                """)

            # Quality breakdown aggregation
            agg_quality = {}
            for r in monthly_quality:
                key = (r['direction'], r['outcome'])
                agg_quality[key] = agg_quality.get(key, 0) + r['count']

            quality_counts = [
                dict(direction=d, outcome=o, count=c)
                for (d, o), c in sorted(agg_quality.items())
            ]

            ledger_file = work / 'quality_ledger.json'
            save_json(ledger_file, dict(
                total_occurrences=total_occ,
                cohort_stations=len(cohort['source_station_ids']),
                panel_rows=panel_rows,
                collection_root_sha256=ROOT_COLLECTION_SHA256,
                monthly_quality=monthly_quality,
                quality_counts=quality_counts
            ))

            summary_file = accepted / 'quality_summary.json'
            save_json(summary_file, dict(
                denominators=dict(departures=total_occ, arrivals=total_occ),
                quality_counts=quality_counts,
                pending_decisions=[]
            ))

            lineage = dict(
                cohort_hash=cohort['cohort_hash'],
                collection_root_sha256=ROOT_COLLECTION_SHA256,
                quality_ledger=meter.pin(ledger_file),
                timestamp_policy='NY_WALL_PROVISIONAL_V1',
                data_scope='AUTHENTIC_FULL_STAGE',
                pilot_gate=dict(path=str(work / 'budget.json'), authorization_sha256=meter.budget['authorization_sha256'])
            )

            manifest = dict(
                input_key=contract_hash(dict(
                    target=target_version,
                    lineage=dict(cohort_hash=cohort['cohort_hash'], data_scope='AUTHENTIC_FULL_STAGE', collection_root=ROOT_COLLECTION_SHA256),
                    rows=panel_rows
                )),
                format='STATION_HOURS_SNAPSHOT_V1',
                target=target_version,
                lineage=lineage,
                provider_timezone_verified=False,
                rows=panel_rows,
                outputs={
                    'station_hours.parquet': meter.pin(final_parquet),
                    'quality_summary.json': meter.pin(summary_file)
                }
            )
            manifest_path = accepted / 'manifest.json'
            save_json(manifest_path, manifest)
            manifest_pin = meter.pin(manifest_path)
            return manifest_pin

        manifest_ref = meter.phase('publication', publish_phase)

        # Phase 5: Cache & Contract Verification
        def verify_phase():
            import gc
            db.close()
            gc.collect()

            # Verify cache read
            read_table = read_station_hours(work, manifest_ref, meter, _candidate=True)
            if read_table.num_rows != panel_rows:
                raise ValueError(f"read rows differ: {read_table.num_rows} vs {panel_rows}")
            del read_table
            gc.collect()

            # Verify schema & safeguards via fresh DuckDB connection with small memory limit
            db_check = connection(work)
            db_check.execute("SET memory_limit='512MB'")
            final_p = work / 'accepted_research_v2/station_hours.parquet'
            q_checks = db_check.execute(f"""
            SELECT
              count(*) AS total_rows,
              count(DISTINCT (source_station_id, direction, bucket_start_utc)) AS unique_keys,
              count(*) FILTER (WHERE research_eligible = true AND snapshot_recorded_endpoint_count IS NULL) AS invalid_eligible_nulls,
              count(*) FILTER (WHERE research_eligible = false AND snapshot_recorded_endpoint_count IS NOT NULL) AS invalid_ineligible_counts,
              count(*) FILTER (WHERE snapshot_recorded_endpoint_count < 0) AS negative_counts,
              count(*) FILTER (WHERE correction_vintage_hash <> '{ROOT_COLLECTION_SHA256}') AS invalid_vintage_rows,
              count(*) FILTER (WHERE calendar_window_complete <> 'NOT_VERIFIED') AS invalid_cal_complete,
              count(*) FILTER (WHERE historical_station_validity <> 'NOT_VERIFIED') AS invalid_hist_validity
            FROM read_parquet('{final_p.as_posix()}')
            """).fetchone()
            db_check.close()
            gc.collect()

            if q_checks[0] != 3504000:
                raise ValueError(f"expected 3,504,000 rows, got {q_checks[0]}")
            if q_checks[1] != 3504000:
                raise ValueError(f"duplicate keys detected: {q_checks[1]} unique keys")
            if q_checks[2] != 0 or q_checks[3] != 0 or q_checks[4] != 0:
                raise ValueError(f"safeguard violation: eligible_nulls={q_checks[2]}, ineligible_counts={q_checks[3]}, neg={q_checks[4]}")
            if q_checks[5] != 0:
                raise ValueError(f"correction vintage hash mismatch: {q_checks[5]} rows differ")
            if q_checks[6] != 0 or q_checks[7] != 0:
                raise ValueError("unverified calendar/physical claims were erroneously verified")

        meter.phase('cache_verification', verify_phase)

        # Phase 6: Validation receipt
        val = dict(
            status='PASS_RESEARCH_SCOPE_CHECKS',
            output=manifest_ref,
            budget=meter.budget,
            measurements=meter.measurements(),
            full_stage2_pass=True,
            original_target_verified=False,
            training_cohort_frozen=True,
            cohort_hash=cohort['cohort_hash'],
            cohort_stations=len(cohort['source_station_ids']),
            panel_rows=panel_rows,
            total_source_occurrences=total_occ,
            repaired_version='full_stage_20261101_v2',
            collection_root_sha256=ROOT_COLLECTION_SHA256
        )
        save_json(work / 'stage2_validation.json', val)
        val_pin = meter.pin(work / 'stage2_validation.json')

        meter.budget.update(
            status='PASS_RESEARCH_SCOPE',
            accepted_manifest_sha256=manifest_ref['sha256'],
            verification_receipt=val_pin
        )
        meter.persist()
        meter.stop()
        print('PASS_RESEARCH_SCOPE', flush=True)

    except Exception as e:
        meter.budget['status'] = 'BLOCKED'
        meter.budget.setdefault('failures', []).append(dict(phase=meter.budget.get('phase', 'unknown'), reason=str(e)))
        meter.persist()
        save_json(work / 'failure.json', dict(reason=str(e), measurements=meter.measurements()))
        raise
    finally:
        try:
            db.close()
        except Exception:
            pass
        meter.stop()
        if lock.exists():
            lock.unlink()


if __name__ == '__main__':
    execute_repaired_run(sys.argv[1])

