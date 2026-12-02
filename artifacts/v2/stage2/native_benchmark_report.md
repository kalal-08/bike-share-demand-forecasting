# Stage 2 native aggregation benchmark


**Full stage execution supersession (2026-11-01):** The native two-pass architecture
evaluated here was approved, implemented, and executed across all 24 months. Stage 2
is complete with verdict PASS_RESEARCH_SCOPE. See full_stage_execution_report.md.


Date: 2026-10-29. Verdict: **PASS_BENCHMARK_ONLY**. Full Stage 2 remains
IN_PROGRESS. No authentic cohort was frozen and no full-history execution occurred.

The April/May pilot grant, accounting and selected-source scope are historical
evidence of a closed execution, not active authority. Full-stage limits remain
proposed; this report does not authorize processing.

## Scope and exact accounting

One worker compared native two-pass processing with compact projection/reuse.
The immutable authorization, original execution evidence, retained fixtures,
profiles, counters and correction receipt are local under
`data/v2/stage2/native_benchmark_20261029_v1/`. Public machine-readable summary:
`native_benchmark_validation.json`.

The sample was fixed before source reads: evenly spaced complete row groups,
including the first/last groups, from four pinned monthly objects. It is not a
source-complete calendar sample or a model evaluation population.

| Month | Source occurrences | Row groups |
| --- | ---: | ---: |
| October 2024 | 185,702 | 12 |
| January 2026 | 194,375 | 12 |
| April 2026 | 164,371 | 3 |
| June 2026 | 199,468 | 200 |
| Unique sample | 743,916 | 227 |

Path A read 380,077 training-source occurrences, then all 743,916 sample
occurrences. Path B read the same 743,916 occurrences once and reused its compact
Parquet projection. Cumulative original-source reads were **1,867,909 / 2,000,000**;
unique occurrences were **743,916 / 1,000,000**. Reads of compact derived files
are separate from original-source reads and are visible in phase I/O telemetry.

The approved 1,800-second grant recorded 556.672 seconds through initial worker
acceptance and 921.295 seconds through the accounting fix, including preparation.
The worker itself ran 72.622 seconds. Synthetic work, including failed cases and
the fix regression, charged 20.457 / 120 seconds. The worker exited 0 before the
later reporting interruption. Reporting after resume did not launch another
worker, reset its clock, or extend its closed processing allowance.

## Measured comparison

| Operation | A: two-pass native | B: compact staging/reuse |
| --- | ---: | ---: |
| Training source read/projection | 2.357 s | Included in staging |
| Training reduction | 3.660 s | 6.092 s |
| Full sample read/projection or staging write | 13.374 s | 14.221 s |
| Final aggregate | 7.220 s | 12.120 s |
| Core total | **26.611 s** | **32.433 s** |

Shared or separately measured costs: authentication-proof reuse 1.206 seconds;
pinned identity lookup 1.585; bounded sequential identity sample 1.622; exact
reconciliation 3.763; output authentication/cache/publication 1.509. Compact
staging retained 39,668,286 bytes. B's final aggregation reported 386,255,627
process read-transfer bytes versus A's 28,737,536; repeated compact scans added
work. These OS counters are not physical-device traffic or cache misses.

A ran first. B could benefit from a warmer OS cache. This is one bounded
comparison, not a randomized repeated performance trial. Prefer A based on this
measurement; do not claim a universal percentage speedup or compare it directly
with the older Python pilot's different scope and layout.

## Correctness and limitations

All six output relations—training/final counts, quality totals and uncertainty
masks—matched through bidirectional `EXCEPT ALL`. Both paths share reducers, so
this demonstrates A/B equivalence, not independent correctness. Independent
correctness evidence comes from reference tests for the cases covered; it does
not establish full-history correctness. Training projection precedes
training-only endpoint reconciliation. Synthetic cases cover duplicate/conflict
rules, separate endpoints, null ride keys, missing station IDs, candidate-hour
masks, future-source/global-flag exclusion and native spilling.

The benchmark resolved exactly 2,000 selected ride keys through existing pinned
identity generations: 36,045 / 48,000 key-generation probes. Other keys are
explicitly `IDENTITY_NOT_BENCHMARKED`, excluded from accepted counts and retained
as uncertainty. Neither final aggregates nor zero counts establish full-snapshot
eligibility. The benchmark does not construct or prove a complete sparse identity
cache; complete cache-construction and full-scope classification costs remain
unmeasured. Production use still requires that completeness proof and exact comparison
with existing lookup semantics.

The final synthetic gate passed 13 tests. One accounting regression was then
added; all five affected native tests passed. Fourteen distinct cases are resolved.
Early syntax/profiler and deliberately constrained memory failures remain charged
and their logs retained. A 64-MB forced-spill fixture completed and reported
112,164,864 temporary bytes. There was no failed authentic processing attempt.

Independent review found four sequential identity SELECTs missing from the query
counter. Their 500,000 examined records had already been reserved. The counter
was corrected from 74 to **78 / 128** without repeating any authentic query.
The original executed script, code descriptor, budget and result remain preserved;
`accounting_correction.json` links the old evidence and tested fixed revision.
The original result's embedded counter is historical, not the corrected authority.
Independent recheck was unavailable because the reviewer hit its usage limit;
the local focused regression passed. No additional agent was launched.

## Resources and bottleneck evidence

- Aggregate sampled/high-water RSS: **928,968,704 bytes** (about 886 MiB), below
  the 2-GiB processing ceiling.
- Sampled additional disk peak: **368,907,086 bytes**, including retained failed
  fixtures, below 4 GiB. No manual cleanup was performed.
- Minimum available RAM: 5,131,878,400 bytes; minimum free disk: 72,558,964,736.
- Corrected hash reservations: 17,371,752 bytes, below 2 GiB. Valid prior byte
  proofs were reused through authenticated small anchors and input continuity;
  no 26.74-GB source rehash was repeated.
- DuckDB used the existing one-thread, configured 512-MB connection and 1-GiB
  spill cap. Its training profile reported 305,659,904 temporary bytes and
  1,023,922,176 peak buffer bytes. The configured memory value is not a process
  RSS ceiling; the separate aggregate process guard remains necessary.
- Resource checks accumulated 43.767 seconds across 1,028 calls. Checks run in
  both worker and watchdog threads; this sum includes overlap/waiting. It is not
  exclusive CPU time or proof that guard calls caused 43.767 seconds of delay.

The observed costs support projection and proof reuse. They do not support
materializing the full training history in the benchmark's wide temporary tables:
even this small sample spilled. Full processing needs bounded partitions and
compact provenance references, with the same exact semantics. A larger memory
limit or a whole-history in-memory table is not the proposed fix.

## Recommendation and revised full-stage proposal

Use two original-source passes: one 58,758,852-occurrence training pass and one
92,085,994-occurrence full-scope pass, nominal total **150,844,846**. Remove the
separate duplicate-discovery source scan. Necessary narrow training reconciliation
partitions remain permitted; reject the extra shared whole-trip staging layer.
Reconcile and authenticate compact outputs instead of rereading valid source data.

Do not carry Python loops over every ride/ID or the fixture-sized dictionary
producer into production. The bounded native implementation must first prove
equivalence, temporal isolation, complete pinned label decisions and checkpoint
recovery. No global/future conflict flags may select the cohort. Do not optimize
guard cadence without preserving allocation headroom and independently enforced
RSS/free-space/runtime safeguards.

Linear scaling of the four A core phases gives about **58 minutes**. This omits
nonlinear spill/cardinality, complete identity projection, full mapping/panel,
independent reconciliation and finalization. A working estimate is **2–4 hours
of authentic processing**, with low confidence; it is not a verified ETA.

Revise the unapproved full-stage proposal to an **8-hour total ceiling**, including
implementation/tests/recovery/finalization, **2 GiB aggregate RSS**, **16 GiB new
disk**, **165 million source-occurrence reservations**, **330 million endpoint
projections**, **500 million derived-relation row reads** and **16 GiB hash
reservations**, retaining existing RAM/free-disk reserves. Identity examinations
remain separately capped. These are proposed upper bounds, not measured needs or
authority to proceed. The broader full-stage grant is not active.

## Handoff and preservation

Only the benchmark harness/tests and scoped evidence/status/plan files changed.
Accepted source objects, Stage 1/old pilot accounting, V1 and scientific contracts
were not replaced. No downloads, ZIP/CSV reparsing, cleanup, dependencies,
PostgreSQL writes, Git mutation, real cohort freeze or Stage 3 occurred.
Full Stage 2 remains IN_PROGRESS; stop after this report and proposal.

Changed public files:

- `scripts/stage2_native_benchmark.py`
- `tests/v2/test_native_benchmark.py`
- `artifacts/v2/stage2/native_benchmark_report.md`
- `artifacts/v2/stage2/native_benchmark_validation.json`
- `artifacts/v2/stage2/full_stage_execution_proposal.md`
- `artifacts/v2/stage2/stage2_verdict.json`
- `docs/PROJECT_STATUS.md`
- `docs/HANDOFF.md`
- `docs/VERIFICATION_LOG.md`

Validation targets were `pytest tests/v2/test_native_benchmark.py
tests/v2/test_research_scope.py -q -p no:cacheprovider --tb=short` (13 passed),
then `pytest tests/v2/test_native_benchmark.py -q -p no:cacheprovider --tb=short`
(five passed after the accounting fix), both through `.venv-v2/Scripts/python.exe
-B -m pytest`, with separate retained basetemp/JUnit/log evidence. The authentic
worker was `.venv-v2/Scripts/python.exe -B -m scripts.stage2_native_benchmark
data/v2/stage2/native_benchmark_20261029_v1`, exit 0. Handoff JSON/path/accounting,
original-code/result hashes, Stage 1 root/closure hashes and targeted documentation
diff checks passed. No original V1 suite was rerun; tracked V1 source/tests/README
have no diff. Branch and HEAD remain unchanged, with 94 dirty/untracked entries.
