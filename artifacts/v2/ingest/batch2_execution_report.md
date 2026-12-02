# Stage 1 Batch 2 final execution report

## Final disposition — 2026-10-26

**BATCH_2_PASS_SOURCE_SNAPSHOT_ONLY.** March–October 2025 are accepted and closed.
The source worker exited successfully; both writer locks are absent. Final
regressions, independent review, post-test authentication, cleanup and inventory
checks passed. The remaining eight months are a proposal only; Stage 2 did not
start. Older checkpoint entries below are retained historical evidence.

### Results and scope

- Exactly 24 unique target months: **16 accepted / 8 remaining**.
- New source occurrences: **36,106,698**; accepted collection: **65,373,506**.
- Batch reservations: **36,143,000**; cumulative reservations: **74,004,000**.
- Reserved download payload: **7,058,573,524 bytes**, including failed debt.
- Collection outcomes: 65,368,908 CANONICAL; 58 CONFLICTING_RIDE_ID;
  483 EXACT_DUPLICATE; 4,057 QUARANTINED. Outcomes reconcile to all occurrences.
- Every admitted member reached EOF with CRC/hash evidence. Independent exact
  identity verification, endpoint reconciliation and genuine zero-reparse caches
  passed for each month. No matching-total shortcut replaced exact proofs.
- Final October manifest SHA-256:
  `e26936ef32936f9d53233a8485ea3b359714269e8209c1d69a78e70f8487a259`.

| Source month | Occurrences | Reserved rows | Archive requests |
| --- | ---: | ---: | ---: |
| 2025-03 | 3,168,271 | 3,172,000 | 4, separately amended |
| 2025-04 | 3,724,596 | 3,728,000 | 4, separately amended |
| 2025-05 | 4,325,553 | 4,330,000 | 1 |
| 2025-06 | 4,759,345 | 4,764,000 | 1 |
| 2025-07 | 4,988,053 | 4,993,000 | 1 |
| 2025-08 | 5,121,533 | 5,127,000 | 1 |
| 2025-09 | 5,287,447 | 5,293,000 | 3 |
| 2025-10 | 4,731,900 | 4,736,000 | 1 |

### Implementation and preserved failures

The shared queue was reused, not replaced: isolated batch routing, authenticated
inherited debt, per-month request extensions, all-path resource metering and
stable closed-month receipts. Bounded census and authenticated transfer-resume
fixes were tested. August used its separately approved replacement namespace and
later checkpoint-only finalization/closeout; failed identity files, source proofs,
all original grants, reservations, code capsules and pause/failure charges remain.
September's two failed requests remain recorded; no fourth request was needed.

Final reporting fixes distinguish unique ride-ID decisions from occurrence
counts, retain failed/recovery resource history and use the owner's timezone for
report dates. Cleanup ignores malformed metadata only inside validated registered
synthetic namespaces; real external dependencies stay protected. A final failing
fixture demonstrated that blank diagnostic strings falsely protected the whole
root; ignoring blank strings fixed this without ignoring explicit root paths.
All producer capsules remain; linked v8 freezes the tested closeout revision.

### Validation commands and results

Commands ran through the existing guarded private `validate` wrapper. Exact
commands, stdout, timings and resources are retained in the named JSON receipts.

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/final-tests/v2b
# 307 passed in 230.48 seconds; final-v2-portable-regression-v3.json

.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/final-tests/v1
# 113 passed in 21.56 seconds; final-1-regression.json

.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_batch2.py tests/v2/test_batch1_reporting.py tests/v2/test_batch2_august_recovery.py tests/v2/test_batch1.py -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/tests/fe2
# 75 passed in 10.13 seconds; final-empty-dependency-green-v1.json

.venv-v2/Scripts/python.exe -B -u -m data.v2.stage1.batch2_202503_202510.final_checks
# Final version: PASS; final_authentication_v2.json

.venv-v2/Scripts/python.exe -B -u -m data.v2.stage1.batch2_202503_202510.final_report
# BATCH_2_PASS_SOURCE_SNAPSHOT_ONLY

git diff --check
# PASS; existing LF/CRLF normalization warnings only
```

The first full V2 attempt had 18 passing tests and 288 setup errors because the
new temporary parent directory did not exist. Its failed receipt is preserved.
After creating that directory, 306 tests passed; the final cleanup fix added one
test and the final suite passed all 307. Earlier environment-specific failures
also remain historical; no dependencies were installed to hide them. The V1
environment does not provide all V2 columnar dependencies, so compatible suites
were deliberately run separately. Linux CI was not executed in this closeout.

Independent fresh-context review found zero Critical/Important/Minor findings;
`batch2_final_review.md` records its scope, exclusions and subsequent primary-agent
cleanup correction. Review exclusions are not treated as verification evidence.

### Cleanup, authentication and resources

All 16 pinned generations, identities and canonical objects were freshly
authenticated. Final authentication took **86.982 seconds**; dependency-checked
exact-file cleanup **366.940 seconds**; genuine parsed-cache reuse **1.158 seconds**.
Source CSV rows reparsed and new row reservations during final checks: **zero**.

Cleanup removed **2,875 registered disposable synthetic fixture files / 45,583,835
bytes**. Exact paths, identity/hash checks and durable intent/outcome journals are
retained privately. No raw ZIP, accepted monthly object, ledger, identity,
required checkpoint, old failure, backup or preflight test bulk was deleted.
Fixture JSON/code remains historical test evidence, not a runnable collection.
The final dry run found zero eligible files remaining. Deleted test fixtures are
regenerable by rerunning their synthetic tests; no trash/backup copy was made.

At report generation: Stage 1 retained logical bytes **37,311,637,670**;
additional against the original baseline **34,188,102,110**. Batch 2 all-path
storage including central raw ZIPs and public companions **19,425,454,455**;
current free disk **99,169,009,664**. Central raw storage is separate from the
Stage 1 directory census and is counted once in the all-path figure. Small
final documentation/receipt writes follow this census and remain inside the
reserved reporting headroom. Source ZIPs remain centrally under `data/raw/`.

The final authentication guard sampled Stage 1 peak **37,352,010,849 bytes**, RSS
**46,333,952 bytes**, minimum free disk **99,126,497,280 bytes** and minimum
available RAM **7,690,485,760 bytes**. These are that guard's measurements, not a
claim about every earlier phase. The final V2 guard sampled RSS 448,163,840 bytes
in the preceding full run; exact final-run values are in validation receipts.
All historical guards are retained, including an unmeasured failed August
heavy-phase interval. **Continuous/all-attempt physical compliance is
NOT_VERIFIED**; file lengths and sampled peaks are not exact NTFS allocation.

Recorded batch elapsed time at final validation was **92,538.030 seconds**,
including preserved wall-time/failure debt, below the 129,600-second grant.
August's exceptional closed-month charge was 37,361.748 seconds; it must not be
presented as a normal two-hour month or refunded. Normal other closed months
were approximately 1.64–2.24 hours. Exact per-phase costs and failed resources
are in `batch2_validation.json`; no unexplained delay is assigned a made-up cause.

### Preservation, changed files and next boundary

Pre-change preservation checked 306 files: 294 unchanged, 12 intentional allowed
changes, none missing. Original accepted-manifest pins match. V1 code, SQL,
original tests, CI, metrics and Git history are preserved. The original dirty
working tree remains unstaged/uncommitted on `stage/0-admission` at
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; no Git mutations occurred.

Intentional baseline changes: shared batch/closeout scripts; bounded census and
acquisition helpers/tests; canonical Stage 1/ADR-0010 grant clauses and kickoff
plan; project status, handoff, verification log and current verdict. New owned
files include the August recovery driver/tests, Batch 2 tests/authorization,
inventory/validation/report/review, private checkpoints and Batch 3 proposal.
`batch2_validation.json` lists exact baseline-relative paths and detailed proofs.
Raw data and row-level quality/provenance remain Git-ignored, not public artifacts.

Stage 0 remains CONDITIONAL_PASS; Stage 1 IN_PROGRESS. Historical station validity,
calendar-window completeness and provider timezone/checksum confirmation remain
unverified; production counts remain NULL. No training, PostgreSQL, dependencies,
deployment, Stage 2 or extra source month was executed during final closeout.

Next proposal: `batch3_proposal.md`, final eight months only. Proposed numeric
budgets require their own authorization; successful Batch 2 does not grant it.
The proposal includes measured-cost runtime/finalization headroom, cache-first
rolling acquisition and prospective exact-file cleanup. It does not authorize
older April–June/Batch 1/2 deletion or claim full Stage 1 PASS automatically.

## Historical execution checkpoints

Status: **ALL_MONTHS_CLOSED_SHARED_CLOSEOUT_ACTIVE**, not final batch acceptance. March–October 2025 are authorized
sequentially by `batch2_authorization_v1.json`; the final eight months are not.

Latest, 2026-10-26: October is closed and all eight Batch 2 source months are
individually accepted SOURCE_SNAPSHOT_ONLY. Monthly closeout passed in 1,093.066
seconds; all 16 reader probes passed; zero deletions. Sixteen snapshots and
65,373,506 occurrences are accepted. Same worker PID 44852/session 67919 is still
performing shared-root closeout; root result.json and all final regression/review/
authentication/reporting gates remain pending. No further month is authorized.
Older in-progress entries below are historical, not current admission claims.

Current checkpoint, 2026-10-26: September is accepted and closed. Exact identity,
endpoint and cache proofs passed; closeout passed in 946.805 seconds, all 15 reader
probes passed, zero deletions. Fifteen snapshots / 60,641,606 occurrences are
accepted, with 69,268,000 cumulative source reservations. Same single v7 worker
PID 44852/session 67919 automatically opened October under the original grant.
The final source month and Batch 2 final verification/review/handoff remain
unfinished. Older August/September in-progress descriptions below are historical.

Current, 2026-10-26: August is accepted and closed. Closeout passed in 837.816
seconds, with 14 reader probes and zero deletions. Fourteen snapshots and
55,354,159 occurrences are accepted. All original failed accounting remains;
final closeout added zero source rows, downloads or builds. PID 44852 / session
67919 resumed September–October under the original grant and frozen v7.
September is open, not yet accepted. Final Batch 2 regression/review/handoff
and the proposal-only Batch 3 plan remain outstanding. Older stops below are
historical observations and must not be treated as current worker status.

Latest, 2026-10-26: all 32 August identity partitions and exact reconciliation
passed; both zero-source cache checks passed after the tested producer-state fix.
Closeout could not reserve 900 seconds with 433.382 left in the separate grant.
Both workers are terminal. The outer budget is BLOCKED and August is not accepted;
13 snapshots remain accepted. No CSV parsing, downloads, replacement identity
builds or cleanup occurred. The private august_finalization_stop_v1.json pins
the completed proofs; august_closeout_proposal_v1.md is an unapproved proposal.
Older in-progress descriptions below are historical, not current worker state.

Latest inspection, 2026-10-26: recovery worker PID 33204 is absent. The replacement
identity completed; 31/32 independent verification partitions are checkpointed.
The recovery stopped when a 900-second forward reservation no longer fit its
9,000-second grant. August reconciliation, cache checks and atomic acceptance
remain unfinished. Thirteen snapshots remain accepted. Resume requires separate
time-only finalization authority, not a replacement build or source reparse.
All prior receipts, counters and the owner-requested pause remain charged.
Earlier live-worker observations below are historical.

## Approved August replacement preparation — 2026-10-26

The owner approved one replacement identity build and 9,000 recovery execution
seconds inside the unchanged aggregate/physical limits. The separate immutable
month_recovery_202508_v1.json links the original grant and failed-budget pin.
No old counter, failed identity or v3 capsule is reset or replaced. Tests first
demonstrated missing namespace/debt safeguards (6 failures), then 27 checks passed.
Explicit activation was subsequently tested RED, then 35 focused recovery,
legacy-recovery, queue and reporting tests passed. All 290 V2 tests subsequently
passed in 317.79 seconds. Single worker PID 33204/session 46369 is live: retained
input authentication passed in 77.876 seconds and ordering reuse in 0.014 seconds.
The separate replacement namespace references the original Parquet without a
copy or source reparse. The replacement identity build completed; its durable
descriptor freshly matches accounting and the July parent pin. Independent
partition verification is active. The new 578,617,344-byte identity SHA-256 is
59be27a5ffca3061c0021dc50199fa07f23f9fa205cd39d94fd3d731e4b84c27.
The descriptor hash is 02d0ac93e3518b024f095b2fdbd8850d3a83bcb2f76265e85a64ebbc6462e6ba.
No August acceptance is claimed. The 555,968-byte v4 capsule
has SHA-256 accc99fc0bb16f14660366a8275c1a3ba55103831f5f151d91381b2d5a629037,
linked to the preserved v3 capsule. Failed identity SHA-256:
0e0f7d6005dc77b05d421de4ea4cc82ba33407f5e068f2a827f4029d637c7c62.

The sibling namespace references original monthly Parquet and validated ordering
instead of copying them. Pinned activation, inherited-debt reconciliation and
combined failed/replacement disk accounting preserve reader and resource contracts.
No new deletion authority is inferred for the replacement namespace. Only after
August acceptance may the existing September–October queue continue. The stop
below remains preserved historical evidence, not a current request for approval.

## August runtime boundary — 2026-10-26

The v3 worker exited with code 1 and `LimitExceeded: monthly maximum runtime`.
PID 17512 is absent and no matching queue workers remain. The partial initial
identity build reached a recorded 3,747,840 occurrences. It has no completed
descriptor or independent verification, and no August manifest was accepted.
The one-build allowance is consumed; automatic replacement is explicitly refused.

There was a 16,761.689-second progress gap. Its cause is NOT_VERIFIED; a targeted
System-event query supplied no confirming sleep/resume evidence. The stopped
receipt records 21,307.698 monthly seconds and 57,691.511 batch seconds. The
attempted 900-second reservation would exceed the 21,600-second monthly maximum.
No gap, failure, unused reservation or old charge is refunded.

July and all earlier accepted artifacts remain preserved. Thirteen snapshots
are accepted; source/ordering proofs for 5,121,533 August rows remain available.
Cumulative source-row reservations remain 63,975,000; payload reservations are
5,099,818,501 bytes. The retained partial identity is 423,366,656 bytes; no files
were deleted or replaced. Ordered proof and July parent pins freshly matched.

The private august_runtime_stop_v1.json records immutable stopped-evidence pins.
The proposed august_recovery_proposal_v1.md requests one replacement build from
retained Parquet and 9,000 new recovery seconds inside the unchanged aggregate
grant, with zero CSV rows/downloads and unchanged physical limits. This requires
owner approval; it was not executed. Earlier live-phase observations follow.

## August initial parse and ordering passed; identity build active

August request 1 completed the 1,000,258,641-byte ZIP, SHA-256
`c15c6f1a3c3084fa03c012a20f88474907cca74119c31e58eb877b753dbc19b1`.
Acquisition passed in 288.849 seconds, member-byte integrity in 22.912 seconds,
and initial parsing in 705.994 seconds. All six members reached EOF/CRC PASS:
five million-row members plus 121,533 rows, total 5,121,533. Reservations are
5,127,000 monthly / 63,975,000 cumulative; failures and unused debt remain.
Logical ordering passed in 151.585 seconds. The one initial identity build is
active in the same v3 worker. Thirteen snapshots are
accepted; this parse is not August acceptance or full Stage 1 PASS.

## July accepted and closed; August registered

July's manifest SHA-256 is
`844f1bf6893e50ee3d03d026d816390849ea582f136d62346f9c21d83c1cbef6`,
freshly matching its finalized budget and closed handoff. All 4,988,053 source
rows are canonical in this monthly snapshot; 9,976,106 directional ledger rows
reconcile, with zero affected parent decisions. Historical identity and calendar
completeness remain NOT_VERIFIED, so production-eligible counts remain NULL.

Measured phases: initial parse 671.577 s; logical ordering 119.237 s;
identity build plus independent verification 4,292.952 s; endpoint reconciliation
309.279 s; candidate/public zero-reparse caches 146.857/68.800 s; registered
cleanup/closeout 686.408 s. All 13 pinned reader probes passed. Zero files/bytes
were eligible for deletion; required artifacts and failed accounting remain.

Thirteen of 24 snapshots are accepted. Batch 2 accepted rows total 20,965,818;
cumulative accepted occurrences are 50,232,626. New reservations are 20,987,000,
cumulative reservations 58,848,000. August was registered automatically in the
same v3 worker; only August–October remain authorized. These are snapshot-only
admissions, not full Stage 1 PASS. Earlier phase observations below are historical.

## June internal checkpoint passed; July independent identity verification active

The four-month March–June checkpoint passed SOURCE_SNAPSHOT_ONLY. All four
manifest hashes freshly match finalized budgets and closed handoffs; exact
monthly rows total 15,977,765. Reservations total 15,994,000 new / 53,855,000
cumulative, retaining all unused and failed debt. Payload reserved at June close
is 3,125,553,108 bytes. Twelve of 24 source snapshots are accepted and closed;
cumulative accepted occurrences 45,244,573. This is not full Stage 1 PASS.

June manifest SHA-256:
`0d1bc8d39d94f2a7de38e2a4d36d1dfc79f707b2e5aa10155842150b63666d6e`.
Exact June totals: 4,759,345 canonical source rows, 9,518,690 endpoint-ledger rows,
zero affected parent decisions and production counts NULL. Registered closeout
passed in 598.327 seconds; all 12 pinned reader probes passed; zero files/bytes
deleted. The private june_internal_checkpoint_v1.json preserves these pins and
the remaining scientific limitations.

The same v3 worker continued July automatically. Parent authentication passed
in 65.872 seconds and official metadata in 2.029 seconds. Four Batch 2 months
remain. No prefetch, new resource allowance, final-eight execution or Stage 2 is
authorized. All older source, failure and phase checkpoints below are historical.

July's first archive request passed in 398.290 seconds, including local
authentication. ZIP bytes 973,875,638; SHA-256
`5c336f33986e229203308f1e177f42d46bce3c6a3a85aac7d412cd7109b3253b`.
Member-byte integrity passed in 2.701 seconds. Initial source parsing passed in
671.577 seconds: all five members reached EOF/CRC PASS, with 4,988,053 source
rows and 4,993,000 reservations. Cumulative reservations are 58,848,000, with
all prior debt preserved. Logical-order verification passed in 119.237 seconds.
The single authorized identity build completed. The durable descriptor hash
matches accounting and pins the unchanged June parent. Independent partition
verification is active; no July acceptance, source reparse or extra request is
claimed. The completed build must not be repeated.

## May closed; June registered closeout active

May is accepted SOURCE_SNAPSHOT_ONLY and closed. Its manifest SHA-256
`4e2cdb00add7bc4ce7cba2c85a6a8ec39455f419c4905340ab8481bb29ec88b5`
freshly matches both the accepted budget and closed handoff. Exact totals:
4,325,553 monthly canonical rows, 8,651,106 directional ledger rows, zero affected
parent decisions and production counts NULL. Independent verification passed
with zero CSV reparse; endpoint reconciliation passed in 297.166 s, candidate
cache 117.160 s, public cache 51.206 s and cleanup/closeout 636.390 s. All 11 pinned
representative reader probes passed. Zero files/bytes deleted.

Eleven of 24 source snapshots are now accepted and closed. Cumulative accepted
occurrences 40,485,228; Batch 2 occurrences 11,218,420. Charged row reservations
49,091,000 cumulative; Batch 2 reservations 11,230,000 and reserved payload
2,196,444,115 bytes. No failures or unused reservations were refunded. The same
worker automatically opened June's separate budget. Five Batch 2 months remain;
no final-eight scope, prefetch or Stage 2 is authorized. Earlier checkpoints follow.

June 2025 first-request acquisition passed in 384.751 seconds, including local
authentication. ZIP bytes 929,043,436; SHA-256
`fdc15ebc98ddef6ffa6825a71616e2f704def8376590881f91b0109cd2d81f9b`.
Member-byte integrity passed in 2.533 seconds. The initial parse subsequently
passed in 707.379 seconds: 4,759,345 rows across five EOF/CRC-verified members.
Reservations are 4,764,000, or 53,855,000 cumulative with no refunds. The same
worker passed logical ordering in 221.003 seconds and completed its one initial
June identity build. The descriptor freshly matches the accounting hash.
Identity build and independent verification passed in 4,626.138 seconds combined.
Endpoint reconciliation passed in 323.610 seconds: 4,759,345 canonical source
rows, 9,518,690 endpoint-ledger rows and zero affected parent decisions; production
counts remain NULL. Candidate cache passed in 105.042 seconds and public cache
in 67.808 seconds, both with zero source reparse. Registered cleanup/closeout is
active; the June closed handoff remains pending. No provider-published
checksum is claimed; no additional request, prefetch or scope change occurred.

## April closed; May initial build active

April is accepted SOURCE_SNAPSHOT_ONLY and closed, with accepted manifest SHA-256
`8ec7b2a71135105ea5fb90f04dda9826c796e7d10410a2fd4b3bf256c684c3fb`,
freshly authenticated against its budget and handoff. Monthly rows 3,724,596,
directional ledger rows 7,449,192, all row outcomes CANONICAL, zero affected parent
decisions; production counts remain NULL. Identity/independent verification passed
in 2,319.506 s, endpoint reconciliation 183.856 s, candidate cache 76.620 s, public
cache 56.093 s and registered cleanup/closeout 390.888 s. No files/bytes deleted.
Ten of 24 monthly snapshots are now accepted and closed.

The same v3 worker automatically continued May 2025. Its first request acquired
the 844,446,636-byte original, SHA-256
`0f5edc46361c4581c614a19cb697271b6f04143f6648b56da8fc18f7310ab103`.
All five members reached EOF/CRC PASS: four million-row members plus 325,553
rows, total 4,325,553. Charged May reservations 4,330,000; cumulative reservations
49,091,000. Acquisition passed in 1,113.054 s, byte integrity 2.152 s, parsing
641.632 s, ordering 162.636 s. Initial identity build is advancing; May is not
accepted. No new grant, prefetch, source reparse or replacement build occurred.

## Approved April recovery v3

The owner explicitly approved one additional April request (four total), without
resetting failed charges or changing any other limit. A separate April amendment
coexists with the original March amendment; per-month tests prevent stacking or
cross-month borrowing. Focused tests: 48 passed in 8.17 seconds. Full V2: 281
passed in 228.54 seconds. Historical V1 113-pass evidence is reused because V1
sources are unchanged, not reported as a new run.

The retained 171,966,464-byte prefix was reauthenticated before freezing linked
capsule v3, SHA-256
`d8a4c02c9c327ca3c99d91249705bc07c0336a72748d892bfaddfb59483837ce`.
The new worker is PID 17512, creation epoch 1792940468.7896187, session 83207.
It reuses March's closed handoff and all prior counters. Parent authentication
passed in 38.530 seconds and cached metadata in 0.011 seconds. Request 4 may
resume only with the pinned entity/range; no prefetch or later grant is implied.
Request 4 subsequently passed: the full April ZIP is 727,249,076 bytes, SHA-256
`5bda09477bb675e5a481a6f68acd367c2cae48e745a97011ca8a22c0073cece4`.
The 307.729-second acquisition phase includes local authentication, not merely
network transfer. Member-byte integrity passed in 11.302 seconds and initial
source parsing has begun. No April acceptance, provider checksum or independent
provider-published byte identity is claimed.
The terminal checkpoint and unapproved proposals below remain historical.

## Latest: April transfer boundary and scoped fixes

March is accepted and closed; nine of 24 monthly snapshots are accepted. April
stopped after three archive requests timed out. PID 42392/session 79427 exited
with code 1; do not interpret the older live-worker statements below as current.
April retains 171,966,464 bytes of the 727,249,076-byte entity. Its checkpoint
SHA-256 is `b916b35acac1724f965d29942cf1d47609b73bceb0bb005e13ea62d92ead9364`.
No April CSV rows were parsed. All failed requests and payload reservations are
preserved; aggregate reserved payload is 796,649,310 bytes and cumulative row
reservations remain 41,033,000. Another archive request requires approval.

The owner subsequently requested diagnosis and fixes. A failing synthetic test
proved that resume rehashed its retained prefix after establishing the HTTP
response, leaving the socket idle during local work. Hashing now occurs before
opening the response, with entity/range checks, durable checkpoints and request
charges preserved. This is a demonstrated defect and plausible timeout
contributor, not proof that every observed timeout had that cause.

The disk census also reconstructed a Path for every traversed directory. It now
carries path strings and temporary-directory state without omitting any file,
ownership, reparse-point or disappeared-journal checks. Alternating measurements
against the authenticated old function returned exactly identical accounting:
old 5.0153/5.0639 seconds, new 4.2276/4.2619 seconds (about 16% improvement).
These are local census timings, not demonstrated download throughput.

The previously recorded closeout null-path defect is fixed: missing inventory
paths no longer become Path(None) or count directories as cached archives.
Focused combined regression: 73 passed in 49.54 pytest seconds. Full V2 regression
passed 279 tests in 252.66 pytest seconds; no new ingestion or acquisition has
been launched with these fixes. The retained April prefix was independently
rehash-verified against its durable length and SHA-256 checkpoint.
The executed v2 capsule and all closed-writer/failure receipts remain unchanged.

## Raw acquisition audit (proposal only)

All nine full cached ZIPs were freshly SHA-256 checked against accepted source
provenance. They total 5,743,054,158 bytes (5.35 GiB); none needs redownloading.
Exactly 15 of the 24 source months lack full ZIPs. April 2025 has the partial
above; the other missing months are May–December 2025, January–March 2026 and
July–September 2026.

Bounded official HEAD requests verified 14 missing-archive sizes. August 2026
timed out twice and remains NOT_VERIFIED for current size; its prior recorded
size is 1,024,034,405 bytes. Using that explicitly provisional value, all 15 full
ZIPs total 11,643,103,548 bytes (10.84 GiB), or 11,471,137,084 incremental bytes
after the retained April prefix. The seven remaining Batch 2 full archives total
6,431,400,184 bytes; incremental bytes are 6,259,433,720 (5.83 GiB).

Observed retained Stage 1 storage was 26,480,559,070 bytes (24.66 GiB), with
347,670,176 bytes in named temporary files during tests, and 119,465,713,664 bytes
(111.26 GiB) free. Temporary names do not establish deletion eligibility. Retained
legacy/failed outputs remain included and protected; no cleanup is authorized
by this audit. The nine cached ZIPs and April prefix are outside Stage 1 and must
be added separately when estimating all-location storage.

March's retained monthly objects use 926,784,129 bytes for a 618,260,276-byte ZIP
(about 1.50 times ZIP size). Extrapolation suggests roughly 16.25 GiB of further
monthly objects for all 15 months, but is not a bound or adequacy proof. Allow up
to 4 GiB rollback plus 1 GiB spill separately; retained identity is already part
of the output estimate. Retain the 10 GiB free-space reserve. Physical free space
appears sufficient for this estimate, but the all-location 32 GiB Batch 2 ceiling
is not safely demonstrated for all 15 months plus processing/failure headroom,
and the final eight months are outside the grant regardless of byte totals.

Recommend one active archive and at most one ready archive, using one sequential
acquisition queue and no concurrent ingestion. The current grant explicitly sets
prefetch=false; even this two-archive arrangement requires a scoped amendment.
Do not start any queue in this audit. Before implementation, approve the exact
months, readiness depth, additional April request count, cumulative request and
payload ceilings including failures, metadata allowance and runtime, raw ownership
accounting, and physical caps. Preserve the existing limits unless a measured
peak-space proposal establishes a necessary, separately approved change. Any
final-eight acquisition requires a new explicit grant; remaining bytes alone
are not authorization.

The smallest immediate recovery approval is one additional April archive request
(four total), resuming only its authenticated prefix under a linked execution
revision. This is not a guarantee against further transport failures. All current
payload/RAM/disk/runtime limits and failed charges remain binding. Remaining Batch
2 payload allowance is 16,383,219,874 bytes; no extra payload allowance is currently
needed for the estimated 6,259,433,720 remaining unique Batch 2 bytes, but failed
reservations must still be included. Enabling one ready archive beyond the active
month is a separate amendment to prefetch=false, not implied by that request.
The final eight months require explicit new scope even if aggregate bytes fit.

## Current recovery checkpoint

Latest source milestone: all four March members reached EOF/CRC PASS with
**3,168,271 parsed source rows** and **3,172,000 charged row reservations**.
Parsing passed in 407.754 seconds and logical ordering in 104.455 seconds.
Identity building is active; independent verification, reconciliation, caches
and atomic acceptance remain outstanding. No new month is accepted yet.
The progress snapshots below are retained historical observations.

Recovery is now running in session 79427, PID 42392, creation epoch
1792932936.4568825. The linked v2 code capsule SHA-256 is
`d7100663c4f1f167a9033f08fab4b3d92648d819dc7fc38a8d70b5fd9ce6b14a`.
The complete rerun passed **276 V2 tests in 244.01 seconds**; 20 current reporting
and recovery checks also passed. The unchanged original V1/Stage 0 113-pass
receipt is reused, not presented as a new run. All 306 eligible pre-change files
were checked: no missing files or unapproved edits. The earlier five failures
were 262-character Windows fixture paths; fresh shorter test paths passed without
changing test assertions or system settings. All failed evidence remains.

March acquisition subsequently passed in 121.433 seconds and member-byte
integrity in 6.243 seconds. The complete 618,260,276-byte ZIP is retained;
exactly four HTTP attempts and 621,471,561 payload bytes are charged, including
earlier unused reservations and metadata. CSV parsing has passed 999,424 source
rows at this checkpoint. These are progress counts, not complete row accounting
or month acceptance. Live monthly counters remain authoritative.

Worker 12552 was safely stopped after the owner approved a scoped guard fix and
one additional March HTTP request. Its exact 297,795,584-byte prefix was verified
before stopping; no CSV rows or identity build had started. All three prior
requests and 301,006,869 reserved payload bytes remain charged. The original
grant is unchanged; the private versioned request extension permits four March
attempts total and leaves every other limit, month and failure charge intact.

Profiling identified depth-multiplied ownership checks inside the disk census.
The exact-count/reparse-safe ownership-inheritance fix passed 56 relevant tests.
Unprofiled local census timings were 13.244 seconds before and 3.770 seconds
after, under different concurrent load; this does not establish network speed.
Resume only from authenticated checkpoints under the linked frozen code revision.
The original v1 launch details below are historical, not the current worker.

Preflight: 273 V2 tests passed in 246.66 seconds; 113 original V1/Stage 0 tests
passed in 19.31 seconds. Syntax/diff checks passed. Frozen original producer and
all eight accepted manifest pins authenticated. The failed bootstrap-format
attempt and its source remain preserved without refunds.

Worker: PID 12552, creation epoch 1792930544.3324988, session 27543. Authenticate
its identity and live private accounting before continuation; this is a launch
checkpoint, not a promise that a process remains running indefinitely.

March's parent authentication passed in 43.320 seconds and official metadata in
2.257 seconds. Its bounded original-archive transfer has started. No new month
has yet passed acceptance. All counts and resource reservations in the monthly
private budget remain authoritative; do not extrapolate transfer progress into
verified source rows or complete coverage.

Eight of exactly 24 months remain accepted SOURCE_SNAPSHOT_ONLY at this
checkpoint. Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.
Production identity/calendar-window completeness and production labels remain
unverified. No cleanup or Git mutations have been performed by this batch.
