# Bounded census speedup and checkpoint recovery — 2026-10-24

The owner asked whether the current monthly verification could be accelerated.
No resource ceiling, source contract or admission check was changed.

## Observations

DuckDB 1.5.6 reported `parquet_metadata_cache=false`. A metadata-only empty-
ordinal probe returned no trip rows. Four repeated warm queries took approximately
0.425 seconds without that cache and 0.034 seconds with it, but probe RSS rose
from approximately 129 MB to 323 MB. These are not full-query timings. Metadata
caching was not enabled: its overall benefit is unproven and the memory cost
would consume headroom under the unchanged 2-GiB limit.

The existing resource monitor repeatedly classified ownership for every file.
A live metadata census of 28,303 files took 8.194 seconds; classifying ownership
once per directory took 2.012 seconds. Live totals differed because the worker
published another checkpoint during the probe; that comparison alone did not
prove identical accounting.

After the controlled checkpoint handoff, the exact quiescent comparison passed:
old census 7.8419228999409825 seconds; new census 1.897689800010994 seconds.
Both produced exactly 18,959,611,481 total bytes, 1,594,105,533 owned bytes and
158 temporary bytes, including identical per-owner totals. This proves the
measured census improvement, not a fourfold end-to-end pipeline speedup.

## Change and preservation

`disk_census` in `src/v2/data/april_pilot.py` resolves non-overlapping ownership
once per directory instead of constructing/comparing paths for every file.
Every file is still enumerated/stat'ed; reparse points are still skipped,
temporary files and vanished rollback journals keep their previous treatment.
RSS, disk, free-space, available-RAM checks, sampling frequency, reservations and
all physical thresholds are unchanged. No accepted artifact was copied/deleted.

Only PID 18564 with the matching launch creation time was suspended and stopped,
after authenticating the complete independent identity proof and 412 exact
comparison ranges (6,750,208 occurrences). The original executed guard code,
budget/proof pins and continuous charges are retained in the private
`performance-recovery-001-*` receipts. No failure/time charge was refunded.

The guarded identity, verifier, projection SQL and their proof scopes are
unchanged. Recovery reuses completed SQL comparisons. It must replay the prefix
for the ordered final digest and aggregate reconciliation because no resumable
hash state was checkpointed; that streaming work is necessary, not a fresh
comparison or CSV parse. The original complete identity is reused in place.

## Tests and current boundary

- New test collection initially failed because `disk_census` was absent (expected red).
- The isolated candidate passed three exact accounting, reparse-point and vanished-journal fixtures.
- Production change: `tests/v2/test_pilot_census.py tests/v2/test_completion_runtime.py tests/v2/test_source_once_checkpoint_recovery.py tests/v2/test_april_pilot.py`: 26 passed in 34.00 seconds.
- Full V2 run under the longer `test-full-census-028` root: 185 passed, 5 failed in 186.21 seconds. All five failures were Windows path-length errors in legacy comparison fixture paths, not census count mismatches. Failed fixtures remain retained.
- The affected `tests/v2/test_may_comparison.py` module passed all 11 tests in 17.42 seconds under the shorter owned `t29` root. No Windows/global setting was changed.
- Recovery's first pre-launch check refused an unstable `psutil.boot_time()` estimate: the recorded and current estimates differed by 2.409 seconds, despite unchanged authorization, inherited charge and continuous uptime. That failed launch made no source changes and remains charged by the uninterrupted accounting origin.
- The restart guard now requires continuity between the charged monotonic timeline and the independently recorded wall-clock interval. It rejects a reset or more than one second of disagreement without modifying the ledger. Boot-time estimates remain diagnostic data, not a stable session identifier. Tests cover estimate drift, monotonic reset and wall-clock discontinuity.
- Final focused run: `tests/v2/test_pilot_census.py tests/v2/test_completion_runtime.py tests/v2/test_identity_verification.py tests/v2/test_source_once_checkpoint_recovery.py tests/v2/test_source_once_integration.py`: 36 passed in 34.00 seconds. No new all-green full-suite claim is made.
- The actual retained clocks agreed within 0.000003 seconds before restart. Terminal session 61070 runs the new worker, preserves the original accounting origin and automatically gates June behind May acceptance. End-to-end recovery and speedup remain pending.

May then June remains the only authorized real scope. No downloads, source CSV
rows/reservations, replacement identity, cleanup, dependency/Git/PostgreSQL changes
or Stage 2 work is authorized by this performance correction.

## Observed comparison throughput after recovery

The preserved prefix was streamed for digest/count reconstruction without
repeating its SQL comparisons. New comparison ranges then resumed normally.
Durable progress samples measured 1,659.124 occurrences/second over original
May ranges 270–411, versus 3,331.685 occurrences/second over new ranges 414–456:
an observed 2.008-times rate ratio. This is not a controlled causal benchmark:
the consecutive ranges differ and the process restarted. It also does not remove
the original elapsed time, tests, interruption or prefix-replay cost. The private
`performance-throughput-observation-001.json` retains exact endpoints/counters.
No full monthly acceptance is inferred from these rate samples.
