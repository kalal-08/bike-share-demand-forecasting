# April–June 2026 local raw-cache audit

## Decision

Reuse the three existing original monthly ZIP snapshots for future separately
authorized V2 ingestion. Do not redownload them merely because Stage 0's historical
inventory did not yet mark May/June as cached. Preserve V1 and the old inventory;
the current 24-month inventory is `source_inventory.json` in this directory.

| Month | Original path | ZIP bytes | CSV members | Local integrity / schema |
| --- | --- | ---: | ---: | --- |
| 2026-04 | data/raw/202604-citibike-tripdata.zip | 164,592,563 | 4 | PASS, matching accepted Stage 0 ZIP |
| 2026-05 | data/raw/202605-citibike-tripdata.zip | 916,981,226 | 5 | PASS, fresh member EOF/CRC/SHA/header checks |
| 2026-06 | data/raw/202606-citibike-tripdata.zip | 1,051,241,498 | 6 | PASS, fresh member EOF/CRC/SHA/header checks |

All 15 member headers match the existing 13-column Stage 1 schema. Each archive
has safe, unique CSV paths and locally contiguous member suffixes. May/June use
stored ZIP members; the reader supports them without extraction or dependency
changes. Per-archive sizes fit the current decompression limits, but ingestion
authorization remains April-only and closed after failure.

ZIP SHA-256:

```text
2026-04 fefc1fca369818baeb9206792e02a098b71b59f263064b6627b42317965e2ffb
2026-05 b9461221fb7ce806d5274b046b4de46414a1d1116ba2bc46c6a870b7bda71adf
2026-06 4ba77e6422cee141041638f988281c13e5ebf72bd9e5ab89638eb5d7d3763f60
```

## Provenance and completeness limits

The V1 loader explicitly names these originals at `scripts/load_trips.py:14–16`;
README setup lists the same files. Local sizes match the previously captured
official Citi Bike S3 listing. These are source-lineage and consistency checks,
not proof of original HTTP retrieval. Retrieval receipts, provider checksums and
remote byte identity are NOT_VERIFIED. Filesystem modification times are not
download dates. No new remote request was made to improve that claim.

April's identical whole-ZIP hash authenticates reuse of the existing Stage 0
member hashes, CRC checks and 3,860,371-row snapshot receipt. Those counts are
historical Stage 0 evidence, not a successful Stage 1 ingestion receipt.
May/June members were verified to EOF as bytes; their trip rows were not decoded.
Logical CSV row validity, duplicate reconciliation, temporal ranges, historical
station validity and contributing-calendar completeness remain NOT_VERIFIED.
Locally contiguous suffixes cannot prove a provider-complete expected member set.

Never treat V1 station-hour tables, predictions or models as V2 ground truth.
Partial March/November samples and unpublished Stage 1 candidate Parquet are also
excluded from the full raw-source inventory and production admission.

## Exactly 24 source months

The inventory covers October 2024 through September 2026 once each:

- Cached originals: April, May and June 2026 (3 months).
- Full archives still required locally: October 2024–March 2026 and July–September
  2026 (21 months). November 2025/March 2026 partial samples do not change this.

This is a cache-first acquisition inventory, not permission to download the
remaining months. Future source registration should pin these archive/member
hashes; an identical valid local cache must take precedence over a download.
An upstream revision must be recorded as a new snapshot, not silently replace
these originals or their provenance.

## Audit execution

`local_cache_audit.json` retains the executed Python, all member hashes and the
scope/resource receipt. Only the three local originals were opened. The first
successful command's stdout was truncated by its output cap; one repeat retained
the full receipt. Both passes together took 11.1540182 measured seconds, decoded
zero trip rows, extracted no files and downloaded zero bytes. The maximum sampled
RSS was 33,349,632 bytes; minimum sampled free disk exceeded 131 GB. These are
sampled measurements, not continuous peaks. April member decompression was not
repeated: its accepted prior evidence was reused by identical ZIP hash.

The audit is separate from the closed ingestion accounting and does not reset or
consume its parsed-row allowance. It does not recover, publish or accept the
failed April candidate. The Stage 1 initial batch remains BLOCKED at authentic
candidate verification; its spill-limit fix currently has synthetic proof only.

For cumulative Stage 1 source-clock planning, validation.json reserves an
additional 60 seconds for this entire local audit, including setup, both passes
and receipt handling. Together with the closed failed run, this is
1,380.6988183999201 seconds against 3,600. No parsed rows were added. The old
FAILED_NO_RETRY receipt is unchanged; unused time is not another retry grant.
