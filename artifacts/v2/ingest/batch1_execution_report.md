# Stage 1 Batch 1 — November 2024 through February 2025

## Final outcome — 2026-10-25

**BATCH_1_PASS_SOURCE_SNAPSHOT_ONLY.** All four months passed admitted-member
EOF/integrity, 32-partition independent identity verification, exact row/endpoint
reconciliation, zero-reparse candidate/public caches and registered cleanup.
Worker 25824/session 29663 exited with code 0. Do not restart it.

| Source month | Occurrences | Charged reservations | Endpoint-quality records | Charged monthly seconds |
| --- | ---: | ---: | ---: | ---: |
| November 2024 | 3,710,134 | 3,714,000 | 7,420,268 | 4,713.487 |
| December 2024 | 2,311,171 | 2,314,000 | 4,622,342 | 2,817.308 |
| January 2025 | 2,124,475 | 2,127,000 | 4,248,950 | 2,739.873 |
| February 2025 | 2,031,257 | 2,034,000 | 4,062,514 | 25,463.619 |

Batch total: 10,177,037 occurrences, 10,189,000 reservations, 20,354,074 endpoint
records. Cumulative reservations: 37,861,000; unused reservations remain charged.
Four archive requests, eight metadata requests and 1,985,637,930 reserved payload
bytes were recorded. Retained ZIP lengths total 1,985,375,702 bytes; these metrics
are distinct. Provider-published checksums/member lists remain NOT_VERIFIED.

No new affected-parent decisions were found. November has 4,057 quarantined
occurrences. The final pinned collection contains 29,266,808 occurrences:
29,262,210 CANONICAL, 483 EXACT_DUPLICATE, 58 CONFLICTING_RIDE_ID and 4,057
QUARANTINED. Earlier duplicate/conflict decisions and old-generation pins remain
preserved. Final manifest SHA-256:
`284a8ab3ece9df0912d35c4c6a263e151cd6228d27367c0ab6b0fc28af22040f`.
The exact inventory now has eight accepted and sixteen remaining source months.

February's original wall-clock failure followed Modern Standby from 05:07:34 to
11:07:57 local. The owner approved a separate 14,400-second February window inside
the original aggregate ceiling, without changing physical limits. Its worker
used 2,988.740 seconds including cleanup, zero additional CSV rows and no downloads.
Original failures, elapsed charges and v1/v2 capsules remain; v3 is separate.
The month-closure regression is fixed without changing earlier close timestamps.

Strict original runtime compliance for the stopped February attempt is **false**:
the guard observed 22,210.218 seconds against the original 14,400-second slice
(21,600-second maximum). Standby prevented timely watchdog enforcement. Separate
recovery approval is not retroactive compliance; the overrun remains charged.
Current admission is supported by subsequently authorized verification, not by
relabeling the failed attempt.

Initial final validation observed 37,345.203 batch elapsed seconds (10.37 hours),
including setup, tests, failures, pauses and standby. Final review/handoff remains
charged to the same 72,000-second origin. Authentic phase telemetry peaked at
461,463,552 process-tree RSS bytes; guarded pre-execution tests at 518,950,912.
February recovery including cleanup sampled 438,865,920 bytes. Logical retained
Stage 1 storage was 24,616,291,847 bytes, 21,492,756,287 above the original baseline.
Sampled batch all-path ownership peaked at 5,147,091,397 bytes and retained Stage 1
at 24,628,691,036 bytes. Exact small-file totals are refreshed in validation.
These are sampled RSS/logical file lengths, not continuous guarantees or exact
NTFS allocated bytes. The original RAM/disk/free-space ceilings were unchanged.

The reporting-fix closeout suites subsequently passed 260 V2 tests in 233.72
seconds and 113 original V1/Stage 0 tests in 19.10 seconds, in separate existing
environments. Their combined process-tree sampled RSS peaked at 553,660,416 bytes,
retained Stage 1 logical files at 24,776,591,584 bytes and batch-owned all-path
files at 5,295,023,023 bytes. These later synthetic-fixture costs are charged too;
the preceding smaller peak figures describe authentic worker execution only.
All 31 focused driver/recovery/report tests passed in 6.11 seconds after moving
the reporter into `scripts/` for clean-checkout test portability. Earlier counts
above remain historical runs, not substituted or combined totals.

Final portable V2 suite after the own-launcher refusal regression: **262 passed
in 230.70 seconds**. The separate original V1/Stage 0 suite remains **113 passed
in 19.10 seconds**. Fresh post-test pinned-chain authentication covered all eight
generations and genuine February source-cache reuse in 136.487 seconds, with zero
CSV rows and unchanged counters. The final post-regression dry run again found
zero eligible files. Latest synthetic verification sampled batch ownership at
5,455,006,185 bytes and retained Stage 1 at 24,936,570,316 bytes; the maximum
observed test RSS remains 553,660,416 bytes. Validation records the final current
logical census separately from these sampled peaks.

Every monthly/shared cleanup plan passed with **zero eligible files / zero bytes
deleted**. Dependency checks retained uncertain caches and all required originals,
objects, identities, quality/provenance, recovery and accounting evidence. Legacy
April–June files and June spills were not touched. Post-cleanup authenticated-chain,
representative reader and genuine cache checks passed without another CSV parse;
representative probes are not a new full-history scan.

Tests: latest focused driver/recovery 27 passed in 7.56 seconds; relevant combined
regressions 73 passed in 55.11 seconds. Earlier broad V2: 247 passed in 272.96
seconds; separate V1/Stage 0: 113 passed in 23.49 seconds. Runs overlap and must
not be represented as one combined total. Expected failing regression evidence
and exact commands are retained in the private execution ledger.

See `batch1_validation.json` for per-member hashes, manifests, phase timings,
reconciliation, preservation and resources; `batch1_inventory.json` for all 24
months. `batch2_202503_202506_proposal.md` is proposal-only. Stage 0 remains
CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED. Historical identity
and calendar completeness remain NOT_VERIFIED; production counts NULL/ineligible;
provider timezone unconfirmed. No Git mutation, dependency change, PostgreSQL,
training, deployment or raw publication occurred.

## Historical in-progress checkpoints

Historical status: **IN_PROGRESS — THREE BATCH MONTHS ACCEPTED; FEBRUARY RUNTIME-BOUND**.

Resume inspection on 2026-10-25 found no Python worker or surviving session
90421. November, December and January receipts are COMPLETE, finalized and
public-cache verified. February's retained source proof records 2,031,257 rows,
three EOF/CRC-PASS members and 2,034,000 reservations; no identity build was
reserved. These records were inspected, not independently reauthenticated now.

February resource_stop.json records monthly runtime expiry, 33,743.91741371155
charged aggregate seconds and 22,210.217835199997 guard-runtime seconds. Its
logical-ordering operation remains unfinished; the cause is not yet established.
An explicit bounded February runtime extension is required before restarting
expensive work. Preserve the 21,600-second historical monthly limit and every
charge. Do not borrow aggregate time, reparse CSVs or download again.

Seven months overall are accepted; seventeen remain unaccepted. Final cleanup,
the recorded closure regression and final batch validation remain pending.
The November-only checkpoint below is historical.

November passed SOURCE_SNAPSHOT_ONLY admission and monthly closeout. Its manifest
SHA-256 is `07aa7c2f1e74bc05c4e78aab653fc8f5a6c787f387ce1e042a78f59d22f429f4`.
Source counts: 3,710,134 occurrences, 3,714,000 charged reservations and 7,420,268
endpoint-quality rows. All 32 independent identity partitions passed, checking
3,710,134 keys with no CSV reparse. Exact reconciliation found 3,706,077 CANONICAL
and 4,057 QUARANTINED monthly outcomes, no affected parent decisions. These are
snapshot classifications, not historically valid production-demand labels.
The pinned collection now contains 22,799,905 occurrences; inherited duplicates
and conflicts remain preserved. Cumulative reservations are 31,386,000.

Candidate/public cache operations passed in 35.319/13.273 s; monthly cleanup and
closeout passed in 101.543 s. Zero eligible month-owned spill files remained, so
zero files/bytes were deleted. Shared test bulk is reserved for final batch cleanup.
The original monthly clock closed at epoch 1792878911.1928906. December then
started automatically in the same session 90421. No other month or later stage
is authorized. The active interim inventory is batch1_inventory.json.

The launch/recovery notes below are historical context, not a claim that the
worker remains in its initial acquisition phase.

Latest recovery checkpoint: session 90421 / body PID 32624, creation
1792874443.1852014, explicitly selects execution_preflight-v2.json and the v2
code capsule. The first launch below exited before metadata/download/rows because
of an optional-byte-field descriptor comparison error. A failing synthetic
regression reproduced it; 22 focused tests and 68 relevant pipeline regressions
passed after the narrow authenticated-reference normalization. The original
receipt, capsule, failed charges and clocks are preserved. Parent authentication
then passed in 12.494 s and official metadata in 2.662 s. November's observed
archive has 724,347,545 bytes, four members and 724,346,979 uncompressed bytes.
Metadata does not establish member EOF or source completeness.

The owner approved the four-month prompt and exact ceilings in
`batch1_authorization_v1.json`. The immutable grant starts at epoch 1792872937;
implementation, tests, diagnosis, acquisition and closeout are all charged.
This is not approval of the other sixteen missing months or Stage 2.

The first, now-stopped worker launched in terminal session 48617, body PID 19692, creation time
1792874197.26431. Authenticate current process/launch state before recovery.
Private evidence is under `data/v2/stage1/batch1_202411_202502/`; each month owns
its sibling `batch1_YYYYMM/` directory and separate durable accounting.

Preflight verified the October parent SHA-256
`2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d`
and 27,672,000 inherited source reservations. The local project-parent filename
inventory found no target-month ZIPs. Raw acquisition remains bounded and official;
the absence of a matching filename is not an integrity or completeness claim.

Implementation reuses the existing source-once helpers. Fresh review identified
download free-space/payload preflight gaps; failing tests reproduced both and
the fixes passed. No original V1/runtime module was modified. Four existing
documentation files received narrow Batch 1 status/authority addenda. The 291-file
pre-change inventory records 287 unchanged files, four intentional documentation
changes and none missing before authentic launch.

Validation before launch:

- Broad V2: 247 passed in 272.96 seconds.
- Separate V1/Stage 0: 113 passed in 23.49 seconds.
- Final batch-focused tests: 21 passed in 5.44 seconds, including three later
  driver-only tests. These counts overlap; there was no single 250-test final run.
- Guarded regression peak process-tree RSS: 518,950,912 bytes; minimum observed
  available RAM: 6,262,059,008 bytes; minimum free disk: 130,350,243,840 bytes.
- Exact original source bytes of 21 imported runtime modules are retained in
  the hash-pinned private executed-code capsule. Original accepted code/evidence
  and every failed charge remain preserved.

The final report will record monthly counts/manifests, phase costs, cleanup
intent/outcome reconciliation, cache checks, inventory and remaining conditions.
Launch and passing synthetic tests are not authentic source acceptance.

Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS and Stage 2 NOT_STARTED.
Historical station validity/calendar completeness remain NOT_VERIFIED, provider
timezone verification remains false and production eligibility remains NULL.
No training, PostgreSQL, dependency changes, Git mutation or raw publication.
