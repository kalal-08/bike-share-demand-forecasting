"""Stream immutable source caches through the final disk-backed ride-ID ledger."""

import hashlib
import json
import sqlite3
from collections import Counter

from src.v2.contracts.trip import arrow_schema


def endpoint_rows(row):
    """Keep raw directional quality independent of collection and production eligibility."""
    common = ('record_index', 'source_month', 'source_manifest_id', 'source_member',
              'source_member_sha256', 'source_row_number', 'row_outcome')
    for side, direction, field, candidate in (('start', 'departures', 'started_at', 'departure'),
                                             ('end', 'arrivals', 'ended_at', 'arrival')):
        instant = row[field + '_utc']
        yield dict({n: row[n] for n in common}, direction=direction,
            raw_station_id=row[side+'_station_raw'], identity_status=row[side+'_identity_status'],
            raw_timestamp=row[field+'_raw'], instant_utc=instant, time_status=row[side+'_time_status'],
            candidates_utc=row[side+'_candidates_utc'],
            time_bucket_utc=instant.replace(minute=0,second=0,microsecond=0) if instant else None,
            raw_id_time_candidate=row[candidate+'_candidate'], production_eligible=None,
            replay_eligible=False,reason_codes=row['reason_codes'])


def logical_digest(db, path, total, guard, batch_size=100000):
    """Sort only bounded ordinal slices; a global wide-string sort exceeds the spill cap."""
    logical = hashlib.sha256()
    count = 0
    for lower in range(1, total+1, batch_size):
        guard()
        upper = min(total, lower+batch_size-1)
        cursor = db.execute("SELECT source_manifest_id,source_member,source_row_number,content_sha256,row_outcome FROM read_parquet(?) WHERE record_index BETWEEN ? AND ? ORDER BY record_index", [str(path),lower,upper])
        while rows := cursor.fetchmany(1000):
            guard()
            for row in rows:
                logical.update((json.dumps(row,separators=(",",":"))+"\n").encode())
                count += 1
    if count != total:
        raise ValueError("logical hash population does not reconcile")
    return logical.hexdigest()


def finalize_ledger(staging_files, ledger_path, accepted, guard, *, batch_size=4096):
    """Late conflicts invalidate every occurrence, without an archive-wide wide-row join."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    from src.v2.data.ingest import connection

    if type(batch_size) is not int or batch_size<=0:
        raise ValueError('finalization batch size must be a positive integer')

    base = arrow_schema().append(pa.field("record_index", pa.int64()))
    full = base.append(pa.field("duplicate_of", pa.int64())).append(pa.field("row_outcome", pa.string()))
    common = ["record_index", "source_month", "source_manifest_id", "source_member",
              "source_member_sha256", "source_row_number", "row_outcome"]
    occurrence = pa.schema([full.field(n) for n in common[:-1] + ["ride_id_raw", "content_sha256", "row_outcome", "duplicate_of"]])
    quality = pa.schema([full.field(n) for n in common] + [
        pa.field("direction", pa.string()), pa.field("raw_station_id", pa.string()),
        pa.field("identity_status", pa.string()), pa.field("raw_timestamp", pa.string()),
        pa.field("instant_utc", pa.timestamp("us", tz="UTC")), pa.field("time_status", pa.string()),
        pa.field("candidates_utc", pa.list_(pa.timestamp("us", tz="UTC"))),
        pa.field("time_bucket_utc", pa.timestamp("us", tz="UTC")), pa.field("raw_id_time_candidate", pa.bool_()),
        pa.field("production_eligible", pa.bool_()), pa.field("replay_eligible", pa.bool_()), full.field("reason_codes")])
    db = sqlite3.connect(ledger_path.resolve().as_uri() + "?mode=ro", uri=True)
    db.execute("PRAGMA query_only=ON")
    db.execute("PRAGMA cache_size=-32768")
    writers = {}
    outcomes, endpoints, times, by_outcome, partitions, months = (Counter() for _ in range(6))
    logical, ordered, total = hashlib.sha256(), True, 0

    def write(name, schema, rows):
        if name not in writers:
            path = accepted / name
            path.parent.mkdir(parents=True, exist_ok=True)
            writers[name] = pq.ParquetWriter(path, schema, compression="zstd")
        if rows:
            writers[name].write_table(pa.Table.from_pylist(rows, schema=schema))

    try:
        write("quarantine.parquet", full, [])
        write("occurrences.parquet", occurrence, [])
        write("quality.parquet", quality, [])
        for source in staging_files:
            for batch in pq.ParquetFile(source).iter_batches(batch_size=batch_size, columns=base.names):
                guard()
                records = batch.to_pylist()
                keys = sorted({r["ride_id_dedup_key"] for r in records if r["ride_id_dedup_key"] is not None})
                identities = {}
                for lower in range(0, len(keys), 500):
                    part = keys[lower:lower+500]
                    identities.update({ride: (first, conflict) for ride, first, conflict in db.execute(
                        "SELECT ride_id,first_row,conflict FROM ids WHERE ride_id IN (" + ",".join("?" for _ in part) + ")", part)})
                canonical, quarantined, occurrences, quality_rows = {}, [], [], []
                for row in records:
                    key = row["ride_id_dedup_key"]
                    first, conflict = identities[key] if key is not None else (None, False)
                    status = ("MISSING_RIDE_ID" if key is None else "CONFLICTING_RIDE_ID" if conflict
                              else "EXACT_DUPLICATE" if row["record_index"] != first else row["row_status"])
                    row.update(duplicate_of=first, row_outcome=status)
                    total += 1
                    ordered = ordered and row["record_index"] == total
                    outcomes[status] += 1
                    months[(row["source_month"], status)] += 1
                    canonical.setdefault(row["source_month"], [])
                    if status == "CANONICAL":
                        canonical[row["source_month"]].append(row)
                    elif status != "EXACT_DUPLICATE":
                        quarantined.append(row)
                    occurrences.append({n: row[n] for n in occurrence.names})
                    if ordered:
                        logical.update((json.dumps([row[n] for n in ("source_manifest_id", "source_member", "source_row_number", "content_sha256", "row_outcome")], separators=(",", ":")) + "\n").encode())
                    quality_rows.extend(endpoint_rows(row))
                    for side, direction, field, candidate in (("start", "departures", "started_at", "departure"), ("end", "arrivals", "ended_at", "arrival")):
                        endpoints[(direction, row[side+"_identity_status"])] += 1
                        times[(direction, row[side+"_time_status"])] += 1
                        by_outcome[(direction, status, "endpoints")] += 1
                        by_outcome[(direction, status, "raw_candidates")] += int(row[candidate+"_candidate"])
                        partitions[(direction, row["source_month"], row[field+"_raw"][:7])] += 1
                for month, rows in canonical.items():
                    write(f"source_month={month}/canonical.parquet", full, rows)
                write("quarantine.parquet", full, quarantined)
                write("occurrences.parquet", occurrence, occurrences)
                write("quality.parquet", quality, quality_rows)
                if total % 262144 == 0:
                    print(f"Cross-month occurrences reconciled={total:,}", flush=True)
        conflicts = db.execute("SELECT count(*) FROM ids WHERE conflict=1").fetchone()[0]
    finally:
        for writer in writers.values():
            writer.close()
        db.close()
    overlap = 0
    if not ordered or conflicts:
        sql = connection(accepted.parent)
        try:
            if not ordered:
                ordered_digest = logical_digest(sql, accepted/"occurrences.parquet", total, guard)
            if conflicts:
                overlap = sql.execute("SELECT coalesce(sum(n-1),0) FROM (SELECT count(*) n FROM read_parquet(?) WHERE row_outcome='CONFLICTING_RIDE_ID' GROUP BY ride_id_dedup_key,content_sha256)", [str(accepted/"quarantine.parquet")]).fetchone()[0]
        finally:
            sql.close()
    return {"parsed_rows": total, "canonical_rows": outcomes["CANONICAL"], "row_outcomes": dict(outcomes),
            "duplicate_intersections": {"conflicting_ride_ids": conflicts, "exact_content_duplicates_inside_conflicts": overlap},
            "endpoint_summary": [dict(direction=d, identity_status=s, endpoints=n, denominator=total, rate=n/total if total else None) for (d,s),n in sorted(endpoints.items())],
            "timestamp_summary": [dict(direction=d, time_status=s, endpoints=n) for (d,s),n in sorted(times.items())],
            "endpoint_by_row_outcome": [dict(direction=d,row_outcome=s,endpoints=by_outcome[(d,s,"endpoints")],raw_candidates=by_outcome[(d,s,"raw_candidates")]) for d,s in sorted({(k[0],k[1]) for k in by_outcome})],
            "partition_observations": [dict(direction=d,source_month=m,source_text_month=t,endpoints=n) for (d,m,t),n in sorted(partitions.items())],
            "source_month_reconciliation": [dict(source_month=m,row_outcome=s,rows=n) for (m,s),n in sorted(months.items())],
            "logical_content_sha256": logical.hexdigest() if ordered else ordered_digest, "production_eligible_endpoints": 0,
            "endpoint_denominator": "all source occurrences including duplicates/quarantines in the versioned collection"}
