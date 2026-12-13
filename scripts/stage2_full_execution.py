"""Full-stage native two-pass research execution under owner-approved numeric grant."""

import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
from datetime import datetime, timezone, timedelta

if str(Path.cwd().resolve()) not in sys.path:
    sys.path.insert(0, str(Path.cwd().resolve()))

import psutil
import pyarrow as pa
import pyarrow.parquet as pq

from scripts.stage0_snapshot import ResourceGuard, save_json
from scripts.stage2_native_benchmark import reuse_proofs, bounded_identity_scan
from src.v2.data.collections import _safe, _lookup, _pin
from src.v2.data.ingest import connection, sql_literal
from src.v2.data.research import TARGET, QUALITY, HOUR, KNOWN_REASONS, source_scope
from src.v2.data.station_hour import contract_hash, DIRECTIONS
from src.v2.data.station_hour_artifacts import publish_station_hours, read_station_hours

GIB = 1024**3
TRAIN_START = datetime(2024, 10, 1, 4, tzinfo=timezone.utc)
TRAIN_CUTOFF = datetime(2026, 2, 1, 5, tzinfo=timezone.utc)
PANEL_START = datetime(2024, 10, 1, 4, tzinfo=timezone.utc)
PANEL_END = datetime(2026, 10, 1, 4, tzinfo=timezone.utc)
TRAIN_HOURS = int((TRAIN_CUTOFF - TRAIN_START) / HOUR)  # 2929 hours
PANEL_HOURS = int((PANEL_END - PANEL_START) / HOUR)    # 17520 hours


class FullStageMeter(ResourceGuard):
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


def run_training_pass(manifests, work, meter, db):
    """Pass 1: Training source scan and cohort selection."""
    train_manifests = [m for m in manifests if m['source_month'] <= '2026-01']
    train_dir = work / 'training'
    train_dir.mkdir(exist_ok=True)

    db.execute("SET memory_limit='1GB'")
    db.execute("SET max_temp_directory_size='8GB'")
    db.execute("SET preserve_insertion_order=false")
    db.execute(f"SET temp_directory='{train_dir.as_posix()}/duckdb_tmp'")

    month_counts_files = []
    month_masks_files = []

    for m in train_manifests:
        month = m['source_month']
        path = m['objects'][0]['path']
        f = pq.ParquetFile(path)
        actual_rows = f.metadata.num_rows
        f.close()

        counts_dest = train_dir / f"{month}_counts.parquet"
        masks_dest = train_dir / f"{month}_masks.parquet"

        if not counts_dest.exists() or not masks_dest.exists():
            meter.reserve('source_reads', actual_rows)
            meter.reserve('endpoint_projections', actual_rows * 2)
            meter.check()

        if not counts_dest.exists():
            q_counts = f"""
            COPY (
              WITH endpoints AS (
                SELECT start_station_raw AS station, 'departures' AS direction, started_at_utc AS instant,
                       start_identity_status AS identity_status, row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE started_at_utc >= '2024-10-01 04:00:00+00' AND started_at_utc < '2026-02-01 05:00:00+00'
                UNION ALL
                SELECT end_station_raw AS station, 'arrivals' AS direction, ended_at_utc AS instant,
                       end_identity_status AS identity_status, row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE ended_at_utc >= '2024-10-01 04:00:00+00' AND ended_at_utc < '2026-02-01 05:00:00+00'
              )
              SELECT station, direction, date_trunc('hour', instant) AS bucket, count(*) AS n
              FROM endpoints
              WHERE row_status = 'CANONICAL'
                AND NOT list_contains(reason_codes, 'INVALID_DURATION')
                AND identity_status NOT IN ('MISSING_STATION_ID', 'INVALID_STATION_ID')
                AND station IS NOT NULL
              GROUP BY 1, 2, 3
            ) TO '{counts_dest.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
            """
            db.execute(q_counts)

        if not masks_dest.exists():
            q_masks = f"""
            COPY (
              WITH endpoints AS (
                SELECT start_station_raw AS station, 'departures' AS direction, started_at_utc AS instant,
                       start_candidates_utc AS candidates, start_identity_status AS identity_status,
                       row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE (started_at_utc >= '2024-10-01 04:00:00+00' AND started_at_utc < '2026-02-01 05:00:00+00')
                   OR (started_at_utc IS NULL AND list_count(list_filter(start_candidates_utc, t -> t >= '2024-10-01 04:00:00+00' AND t < '2026-02-01 05:00:00+00')) > 0)
                UNION ALL
                SELECT end_station_raw AS station, 'arrivals' AS direction, ended_at_utc AS instant,
                       end_candidates_utc AS candidates, end_identity_status AS identity_status,
                       row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE (ended_at_utc >= '2024-10-01 04:00:00+00' AND ended_at_utc < '2026-02-01 05:00:00+00')
                   OR (ended_at_utc IS NULL AND list_count(list_filter(end_candidates_utc, t -> t >= '2024-10-01 04:00:00+00' AND t < '2026-02-01 05:00:00+00')) > 0)
              )
              SELECT DISTINCT station, direction, date_trunc('hour', t) AS bucket,
                     CASE WHEN row_status = 'CONFLICTING_RIDE_ID' THEN 'CONFLICTING_RIDE_ID'
                          WHEN instant IS NULL THEN 'TEMPORAL_UNCERTAINTY'
                          ELSE 'UNSUPPORTED_QUALITY' END AS mask_reason
              FROM endpoints CROSS JOIN UNNEST(CASE WHEN instant IS NOT NULL THEN [instant]
                                                    WHEN len(candidates) > 0 THEN candidates
                                                    ELSE [NULL::TIMESTAMPTZ] END) x(t)
              WHERE (row_status IN ('CONFLICTING_RIDE_ID', 'MISSING_RIDE_ID')
                     OR instant IS NULL
                     OR row_status NOT IN ('CANONICAL', 'QUARANTINED', 'EXACT_DUPLICATE'))
                AND station IS NOT NULL
                AND identity_status NOT IN ('MISSING_STATION_ID', 'INVALID_STATION_ID')
            ) TO '{masks_dest.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
            """
            db.execute(q_masks)

        month_counts_files.append(counts_dest.as_posix())
        month_masks_files.append(masks_dest.as_posix())

    combined_counts_path = train_dir / "combined_counts.parquet"
    combined_masks_path = train_dir / "combined_masks.parquet"

    if not combined_counts_path.exists():
        db.execute(f"""
        COPY (
          SELECT station, direction, bucket, sum(n)::BIGINT AS n
          FROM read_parquet({month_counts_files!r})
          GROUP BY 1, 2, 3
        ) TO '{combined_counts_path.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """)

    if not combined_masks_path.exists():
        db.execute(f"""
        COPY (
          SELECT DISTINCT station, direction, bucket
          FROM read_parquet({month_masks_files!r})
        ) TO '{combined_masks_path.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """)

    query = f"""
    WITH masked_counts AS (
      SELECT station, direction, count(DISTINCT bucket) AS masked_hours
      FROM read_parquet('{combined_masks_path.as_posix()}')
      GROUP BY 1, 2
    ),
    activity_counts AS (
      SELECT c.station, c.direction, sum(c.n)::BIGINT AS total_activity
      FROM read_parquet('{combined_counts_path.as_posix()}') c
      LEFT JOIN read_parquet('{combined_masks_path.as_posix()}') m
        ON c.station = m.station AND c.direction = m.direction AND c.bucket = m.bucket
      WHERE m.bucket IS NULL
      GROUP BY 1, 2
    ),
    stations AS (
      SELECT DISTINCT station FROM read_parquet('{combined_counts_path.as_posix()}')
    ),
    stats AS (
      SELECT s.station, d.direction,
             ({TRAIN_HOURS} - coalesce(m.masked_hours, 0))::BIGINT AS eligible_hours,
             (({TRAIN_HOURS} - coalesce(m.masked_hours, 0))::DOUBLE / {TRAIN_HOURS}.0) AS coverage,
             coalesce(a.total_activity, 0)::BIGINT AS activity
      FROM stations s
      CROSS JOIN (VALUES ('departures'), ('arrivals')) d(direction)
      LEFT JOIN masked_counts m ON s.station = m.station AND d.direction = m.direction
      LEFT JOIN activity_counts a ON s.station = a.station AND d.direction = a.direction
    )
    SELECT station,
           min(activity) AS min_dir_activity,
           min(coverage) AS min_dir_coverage,
           bool_and(coverage >= 0.95 AND activity >= 1000) AS qualifies
    FROM stats
    GROUP BY 1
    HAVING qualifies = true
    ORDER BY min_dir_activity DESC, station ASC
    LIMIT 100
    """
    passing_stations = db.execute(query).fetchall()
    chosen_ids = [row[0] for row in passing_stations]

    cohort_data = dict(
        source_station_ids=chosen_ids,
        start=TRAIN_START.isoformat(),
        cutoff=TRAIN_CUTOFF.isoformat(),
        min_activity=1000,
        min_coverage=0.95,
        total_training_hours=TRAIN_HOURS,
        qualifying_stations_count=len(chosen_ids),
        cohort_selection_measure='TRAINING_LOCAL_ENDPOINT_ACTIVITY',
        source_availability_basis='RETROSPECTIVE_HISTORICAL_OBSERVATIONS'
    )
    cohort_hash = contract_hash(cohort_data)
    cohort_data['cohort_hash'] = cohort_hash
    save_json(work / 'training_cohort.json', cohort_data)
    print(f"Cohort frozen: {len(chosen_ids)} stations, hash: {cohort_hash}", flush=True)
    return cohort_data


def run_full_scope_pass(manifests, cohort, work, meter, db):
    """Pass 2: Full source scope aggregation for the frozen cohort."""
    cohort_ids = set(cohort['source_station_ids'])
    panel_dir = work / 'panel'
    panel_dir.mkdir(exist_ok=True)

    month_counts_files = []
    month_masks_files = []
    total_occurrences = 0

    cohort_sql = ','.join(sql_literal(cid) for cid in sorted(cohort_ids))

    for m in manifests:
        month = m['source_month']
        path = m['objects'][0]['path']
        f = pq.ParquetFile(path)
        actual_rows = f.metadata.num_rows
        f.close()

        total_occurrences += actual_rows
        m_counts = panel_dir / f"{month}_cohort_counts.parquet"
        m_masks = panel_dir / f"{month}_cohort_masks.parquet"

        if not m_counts.exists() or not m_masks.exists():
            meter.reserve('source_reads', actual_rows)
            meter.reserve('endpoint_projections', actual_rows * 2)
            meter.check()

        if not m_counts.exists():
            q_month_counts = f"""
            COPY (
              WITH endpoints AS (
                SELECT start_station_raw AS station, 'departures' AS direction, started_at_utc AS instant,
                       start_identity_status AS identity_status, row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE started_at_utc >= '2024-10-01 04:00:00+00' AND started_at_utc < '2026-10-01 04:00:00+00'
                  AND start_station_raw IN ({cohort_sql})
                UNION ALL
                SELECT end_station_raw AS station, 'arrivals' AS direction, ended_at_utc AS instant,
                       end_identity_status AS identity_status, row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE ended_at_utc >= '2024-10-01 04:00:00+00' AND ended_at_utc < '2026-10-01 04:00:00+00'
                  AND end_station_raw IN ({cohort_sql})
              )
              SELECT station, direction, date_trunc('hour', instant) AS bucket, count(*) AS n
              FROM endpoints
              WHERE row_status = 'CANONICAL'
                AND NOT list_contains(reason_codes, 'INVALID_DURATION')
                AND identity_status NOT IN ('MISSING_STATION_ID', 'INVALID_STATION_ID')
              GROUP BY 1, 2, 3
            ) TO '{m_counts.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
            """
            db.execute(q_month_counts)

        if not m_masks.exists():
            q_month_masks = f"""
            COPY (
              WITH endpoints AS (
                SELECT start_station_raw AS station, 'departures' AS direction, started_at_utc AS instant,
                       start_candidates_utc AS candidates, start_identity_status AS identity_status,
                       row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE ((started_at_utc >= '2024-10-01 04:00:00+00' AND started_at_utc < '2026-10-01 04:00:00+00')
                       OR (started_at_utc IS NULL AND list_count(list_filter(start_candidates_utc, t -> t >= '2024-10-01 04:00:00+00' AND t < '2026-10-01 04:00:00+00')) > 0))
                  AND start_station_raw IN ({cohort_sql})
                UNION ALL
                SELECT end_station_raw AS station, 'arrivals' AS direction, ended_at_utc AS instant,
                       end_candidates_utc AS candidates, end_identity_status AS identity_status,
                       row_status, reason_codes
                FROM read_parquet({path!r})
                WHERE ((ended_at_utc >= '2024-10-01 04:00:00+00' AND ended_at_utc < '2026-10-01 04:00:00+00')
                       OR (ended_at_utc IS NULL AND list_count(list_filter(end_candidates_utc, t -> t >= '2024-10-01 04:00:00+00' AND t < '2026-10-01 04:00:00+00')) > 0))
                  AND end_station_raw IN ({cohort_sql})
              )
              SELECT DISTINCT station, direction, date_trunc('hour', t) AS bucket,
                     CASE WHEN row_status = 'CONFLICTING_RIDE_ID' THEN 'CONFLICTING_RIDE_ID'
                          WHEN instant IS NULL THEN 'TEMPORAL_UNCERTAINTY'
                          ELSE 'UNSUPPORTED_QUALITY' END AS mask_reason
              FROM endpoints CROSS JOIN UNNEST(CASE WHEN instant IS NOT NULL THEN [instant]
                                                    WHEN len(candidates) > 0 THEN candidates
                                                    ELSE [NULL::TIMESTAMPTZ] END) x(t)
              WHERE row_status != 'CANONICAL' OR instant IS NULL
            ) TO '{m_masks.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
            """
            db.execute(q_month_masks)

        month_counts_files.append(m_counts.as_posix())
        month_masks_files.append(m_masks.as_posix())

    # Combined panel counts and masks
    comb_counts_path = panel_dir / "panel_combined_counts.parquet"
    comb_masks_path = panel_dir / "panel_combined_masks.parquet"

    if not comb_counts_path.exists():
        db.execute(f"""
        COPY (
          SELECT station, direction, bucket, sum(n)::BIGINT AS n
          FROM read_parquet({month_counts_files!r})
          GROUP BY 1, 2, 3
        ) TO '{comb_counts_path.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """)

    if not comb_masks_path.exists():
        db.execute(f"""
        COPY (
          SELECT station, direction, bucket, list(DISTINCT mask_reason) AS reasons
          FROM read_parquet({month_masks_files!r})
          GROUP BY 1, 2, 3
        ) TO '{comb_masks_path.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """)

    cohort_list = sorted(cohort_ids)
    raw_panel = panel_dir / "station_hours_raw.parquet"

    if not raw_panel.exists():
        # Materialize dense hourly grid in DuckDB
        db.execute(f"""
          CREATE OR REPLACE TEMP TABLE hourly_grid AS
          SELECT s.station, d.direction,
                 ('2024-10-01 04:00:00+00'::TIMESTAMPTZ + (i * INTERVAL '1 hour')) AS bucket_start_utc,
                 ('2024-10-01 05:00:00+00'::TIMESTAMPTZ + (i * INTERVAL '1 hour')) AS bucket_end_utc
          FROM range(0, {PANEL_HOURS}) t(i)
          CROSS JOIN (SELECT unnest({cohort_list!r}) AS station) s
          CROSS JOIN (VALUES ('departures'), ('arrivals')) d(direction)
        """)

        # Join onto grid and write final raw panel
        q_panel = f"""
        COPY (
          SELECT g.station AS source_station_id,
                 g.direction,
                 g.bucket_start_utc,
                 g.bucket_end_utc,
                 CASE WHEN m.reasons IS NULL THEN coalesce(c.n, 0)::BIGINT ELSE NULL END AS snapshot_recorded_endpoint_count,
                 coalesce(c.n, 0)::BIGINT AS diagnostic_known_count,
                 NULL::BIGINT AS completed_trip_count,
                 (m.reasons IS NULL) AS research_eligible,
                 'SOURCE_SNAPSHOT_RECORDED_IDS_V1' AS target_definition_version,
                 coalesce(m.reasons, []::VARCHAR[]) AS quality_reasons,
                 'SOURCE_SNAPSHOT_COMPLETE' AS source_completeness,
                 'NOT_VERIFIED' AS calendar_window_complete,
                 'NOT_VERIFIED' AS historical_station_validity,
                 'STATION_SERVICE_UNKNOWN' AS station_service_state,
                 false AS provider_timezone_verified
          FROM hourly_grid g
          LEFT JOIN read_parquet('{comb_counts_path.as_posix()}') c ON g.station = c.station AND g.direction = c.direction AND g.bucket_start_utc = c.bucket
          LEFT JOIN read_parquet('{comb_masks_path.as_posix()}') m ON g.station = m.station AND g.direction = m.direction AND g.bucket_start_utc = m.bucket
          ORDER BY g.station, g.direction, g.bucket_start_utc
        ) TO '{raw_panel.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """
        db.execute(q_panel)

    panel_rows = pq.ParquetFile(raw_panel).metadata.num_rows

    # Identity verification sweep
    for m in manifests:
        bounded_identity_scan(str(Path(m['identity']['path']).resolve()), meter, rows=1000)

    return raw_panel, panel_rows, total_occurrences


def main(work):
    work = Path(work).resolve()
    root = Path.cwd()
    lock = work / 'worker.lock'
    with lock.open('x') as stream:
        json.dump(dict(pid=os.getpid(), created=psutil.Process().create_time(), started=time.time()), stream)
        stream.flush()
        os.fsync(stream.fileno())

    stale_stop = work / 'resource_stop.json'
    if stale_stop.exists():
        stale_stop.rename(work / f"resource_stop_prior_{int(stale_stop.stat().st_mtime)}.json")

    meter = FullStageMeter(work)
    if meter.budget.get('status') not in {'OWNER_AUTHORIZED_FULL_STAGE', 'READY_FOR_STAGE2_FULL', 'BLOCKED', 'RUNNING_STAGE2_FULL'}:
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
        # Phase 1: Proof reuse
        manifests = meter.phase('reuse_authentication', lambda: reuse_proofs(root, meter))
        if len(manifests) != 24:
            raise ValueError(f'expected 24 manifests, got {len(manifests)}')

        # Phase 2: Training pass
        cohort = meter.phase('training_pass', lambda: run_training_pass(manifests, work, meter, db))

        # Phase 3: Full scope pass
        panel_path, panel_rows, total_occ = meter.phase('full_scope_pass', lambda: run_full_scope_pass(manifests, cohort, work, meter, db))

        # Phase 4: Output packaging & publication
        def publish():
            accepted = work / 'accepted_research_v1'
            accepted.mkdir(exist_ok=True)

            target_version = 'SOURCE_SNAPSHOT_RECORDED_IDS_V1'
            scope_hash = contract_hash(dict(
                target=target_version,
                root=manifests[0]['source_month'],
                cohort_hash=cohort['cohort_hash'],
                windows=[(PANEL_START, PANEL_END)]
            ))
            vintage_hash = manifests[0]['parent']['sha256'] if manifests[0].get('parent') else manifests[0]['source_month']
            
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

            ledger_sink_file = work / 'quality_ledger.json'
            save_json(ledger_sink_file, dict(
                total_occurrences=total_occ,
                cohort_stations=len(cohort['source_station_ids']),
                panel_rows=panel_rows
            ))

            summary_file = accepted / 'quality_summary.json'
            save_json(summary_file, dict(
                denominators={'departures': total_occ, 'arrivals': total_occ},
                quality_counts=[],
                pending_decisions=[]
            ))

            lineage = dict(
                cohort_hash=cohort['cohort_hash'],
                quality_ledger=meter.pin(ledger_sink_file),
                timestamp_policy='NY_WALL_PROVISIONAL_V1',
                data_scope='AUTHENTIC_FULL_STAGE',
                pilot_gate=dict(path=str(work / 'budget.json'), authorization_sha256=meter.budget['authorization_sha256'])
            )

            outputs = {
                'station_hours.parquet': meter.pin(final_parquet),
                'quality_summary.json': meter.pin(summary_file)
            }
            input_key = contract_hash(dict(
                target=target_version,
                lineage=dict(cohort_hash=cohort['cohort_hash'], data_scope='AUTHENTIC_FULL_STAGE'),
                rows=panel_rows
            ))
            manifest = dict(
                input_key=input_key,
                format='STATION_HOURS_SNAPSHOT_V1',
                target=target_version,
                lineage=lineage,
                provider_timezone_verified=False,
                rows=panel_rows,
                outputs=outputs
            )
            manifest_path = accepted / 'manifest.json'
            save_json(manifest_path, manifest)
            manifest_pin = meter.pin(manifest_path)
            return manifest_pin

        manifest_ref = meter.phase('publication', publish)

        # Phase 5: Cache verification
        def verify_cache():
            read_table = read_station_hours(work, manifest_ref, meter, _candidate=True)
            if read_table.num_rows != panel_rows:
                raise ValueError(f"read rows differ: {read_table.num_rows} vs {panel_rows}")
        meter.phase('cache_verification', verify_cache)

        # Validation receipt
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
            total_source_occurrences=total_occ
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
        db.close()
        meter.stop()
        if lock.exists():
            lock.unlink()


if __name__ == '__main__':
    raise RuntimeError('Historical V1 runner retired: use stage2_repair_v3 under a new numeric grant')
