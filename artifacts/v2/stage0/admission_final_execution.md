# Final Stage 0 execution record

Current outcome, 2026-10-21 Asia/Kolkata: **CONDITIONAL_PASS** (SOURCE_SNAPSHOT_ONLY)
under ADR-0008, not full production PASS. The memory-recovery outcome at the end
of this record supersedes earlier prepared/blocked execution checkpoints without
rewriting them. Stage 1 remains unauthorized. No new source experiment is needed
for this completed positive snapshot proof.

Date: 2026-10-21, Asia/Kolkata. Authority: owner instruction to implement the
audited final-verification prompt; ADR-0009 records the applied corrections and
reaffirmed architectural directions. Canonical plan and Stages 0–8 are unchanged.

## Preflight and selected strategy

Verified branch `stage/0-admission`, HEAD
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; extensive existing work is preserved.
A pre-edit hash inventory covers 116 nonignored files. Initial reserved rows are
1,906,001; two closed source runs total 529.048914300045 seconds. Neither debt nor
failed evidence is reset. The new check-specific ceilings are 8,000,000 rows and
3,600 seconds. General row limit remains 500,000.

Select a fresh isolated scan, not an untested resume reconstruction. All four
members must reach EOF under their pinned hashes/CRC. Existing estimates suggest
approximately 3.85 million rows and 24 processing minutes; these are not verified
full counts or completion guarantees. Remaining authorization is 6,093,999 rows
and 3,070.95 seconds, with stop guards. At most two attempts are authorized, not
two automatic restarts; stop after success or an unrecoverable/exhausted failure.

The same-directory disposable budget/receipt probe passed, including a real
Windows reader release. It changed no authoritative budget or closed receipt.
`pip check` found no broken requirements. Free disk observed 140,013,449,216 bytes.
Available physical RAM was approximately 208 MB (99.2% used); no unrelated process
was stopped. To remain conservative, this run lowers its RSS cap to 128 MiB and
adds a 64 MiB machine-available-RAM stop guard. Original maximum RSS/disk/free-space
limits remain 2 GiB/2 GiB/10 GiB; retained failed outputs count against disk.

## Test-first implementation

The new explicit final-run CLI test first failed on the absent option, then
passed. It proves both previous attempts' time/disk/debt and reports are retained,
the 8-million exception does not alter the general limit, and output reuse fails.
A separate new available-RAM fixture first failed on the missing guard argument,
then passed after the small safety addition. Existing writer/DST/quality/leakage
tests remain active. Final executed commands/results are in the validation JSON;
no archive row was processed during synthetic tests or preflight.

## Authorized source command

`.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot --execute-approved-stage0-final`

This command hashes and scans the existing cached April ZIP, uses new
`snapshot_final_verification.json`/`snapshot_final_parse_exception.json` paths and
retains private scratch under a unique ignored run folder. It uses station
`5276.04`, both directions and April 15–21 daily origins at 04:00Z. All 24 leads
use the approved UTC-week baseline. No models, downloads or PostgreSQL writes.

Run the ADR-0008 diagnostic independently of missing production identity/calendar
evidence. Production counts remain NULL/ineligible where evidence is missing.
Historical service state stays separate; no new continuous-operation gate is
introduced. Snapshot success can support only CONDITIONAL_PASS with all other
applicable requirements, not a full-PASS or production-accuracy claim.

## Final audit corrections and pre-source validation

Using surgical-patch and test-driven-development, the failed-preflight tests first
failed twice because an active receipt already existed. The runner now completes
hash/resource preflight before receipt activation, and stops its watchdog on setup
failure. The in-process CLI fixture isolates pytest's imported-package footprint;
it still asserts the real final-run 128 MiB RSS and 64 MiB available-RAM settings.
Dedicated resource-rejection tests continue to exercise the real guard.

Fresh focused command:
`.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short`
Result: 98 passed in 8.30 seconds.

Fresh full command:
`.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`
Result: 111 passed in 11.45 seconds. The preceding audit's 108-pass/1-failure
result is superseded for the current code, not erased from history.

Ruling: reuse this execution ledger and the existing dedicated branch rather than
creating another worktree/roadmap or committing checkpoint changes. The owner
requires preservation of this checkout and unstaged/uncommitted work. No cleanup
or branch-finishing workflow is authorized. The final review covers working files,
not just a commit range, because the changes are deliberately uncommitted.

ADR-0009 is now reflected in master R2, Phase 2 amendments, current status/handoff
and the verdict. The old verdict is preserved as stage0_verdict-before-admission-final.json.
The architecture directions are accepted; this does not certify benchmark, data,
publication or deployment gates. Stages 0–8 and production C2–C6 are unchanged.

Status: PREPARED, not yet passing evidence. Do not infer admission from this record.

## Contract-to-code traceability

| Contract | Responsible implementation | Proof and limitation |
|---|---|---|
| ADR-0007 independent, time-valid endpoint targets | `stage0_followup.quality_probe`, `validated_station_intervals` | Exact synthetic endpoint/ledger/validity tests; real production identity still NOT_VERIFIED |
| ADR-0008 isolated raw-ID diagnostic | `stage0_snapshot.SnapshotLedger` | Separate source-ID categories and private provenance; every production count stays NULL |
| Member integrity and duplicate reconciliation | `scan_snapshot`, `HashingReader`, private SQLite primary key | Full EOF/bytes/SHA/CRC and exact/conflicting duplicate accounting required before snapshot completion |
| ADR-0006 provisional time and DST | `timestamp_endpoint`, `physical_hours`, snapshot incomplete masks | 23/25-hour, spring skip, repeated-hour quarantine and uncertainty fixtures; provider confirmation remains false |
| Weekly baseline and all 24 leads | `seasonal_prediction`, `evaluate_origins` | Only origin + (lead - 1) hours - 168 hours is read; targets separate; positive real proof still pending |
| Forecast/replay separation | Both probes' replay flags and lineage | Diagnostic endpoints do not admit linked trips or synthetic external flows; no simulator executed |
| Durable cumulative limits | `ExceptionBudget`, `save_json`, `ResourceGuard` | Charge before decode, preserve failed candidates, bounded sharing retries, watchdog and free-space/RAM stops |
| V1 preservation and local-only operation | Existing dedicated branch and hash checkpoint | No V1/dependency/CI changes, training, PostgreSQL write, Git mutation or Stage 1 |

The source worker is active under session 54311. The prepared-status paragraph
above describes the pre-run checkpoint, not a completed source result. Only its
terminal report and independent reconciliation may support an updated verdict.

## First final-check attempt: stopped on host-memory reserve

Session 54311 is terminal; no Python worker remains. The private resource stop
records available RAM 41,586,688 bytes, below the unchanged 64 MiB reserve.
Worker peak RSS was 73,039,872 bytes, runtime 832.1490536000347 seconds, peak
additional disk 229,750,661 bytes and minimum free disk 139,766,071,296 bytes.
The guard stopped unsafe work; this is not an observed source corruption or a
repeat of the prior Windows writer denial. Tool exit status was 1; the native
watchdog exit code was not independently captured and is not inferred.

Stdout verified member 1 at 965,093 rows and member 2 at cumulative 1,930,186.
No final exact parsed-row count or origin evaluation survived. The private
SQLite, rollback journal and resource_stop.json remain untouched; do not open
the interrupted database in writable mode or infer a resumable checkpoint.
The incomplete RUNNING header is retained as snapshot_final_interrupted_header.json;
snapshot_final_verification.json records terminal closure, not positive proof.
The closed receipt reconciles authoritative reservations upward to 3,894,001.
No reserved or unused rows are refunded. One extra second conservatively charges
watchdog shutdown: accounted time 833.1490536000347 seconds for this attempt.

Ruling: use the already authorized second and last attempt only after recovered
RAM is at least 512 MiB and regression checks pass. A subsequent observation was
652,742,656 available bytes; no user process or security setting was changed.
Remaining rows are 4,105,999. Expected full scan is approximately 3.85–3.86 million
rows, not a verified count; cumulative time remaining is 2,237.802 seconds.
At the interrupted attempt's rate, a fresh scan is estimated at about 27 minutes;
remaining time is about 37 minutes. Conservative retained disk charge is
406,986,119 bytes, leaving over 1.7 GB under the 2 GiB cumulative bound. These
estimates support an attempt, not guaranteed success; hard guards still stop it.

The explicit --execute-approved-stage0-final-retry option uses distinct paths,
requires all three prior receipts closed, includes the shutdown charge and
preserves the original general ceiling and scientific gates. Its synthetic test
first failed on the absent CLI option; no retry loop or third attempt is added.

The owner replied "check now" after the memory-headroom request. Fresh preflight
observed 1,262,444,544 available RAM bytes (1.176 GiB), 139,715,248,128 free disk
bytes and no existing Python source worker. This clears the 512 MiB start
threshold. The second and last attempt is now launched with
`.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot --execute-approved-stage0-final-retry`.
No additional attempt or higher ceiling is authorized if it stops. Current tests
before this attempt: 99 focused in 9.37 seconds and 112 full-suite in 13.42 seconds.

## Final outcome: BLOCKED, both attempts used

The second session, 57236, is terminal. Its resource_stop.json records available
RAM 16,031,744 bytes, peak worker RSS 58,896,384 bytes, observed runtime
28.339246499934234 seconds, peak additional disk 25,907,772 bytes and minimum
free disk 139,688,161,280 bytes. The host fell from 1.176 GiB available at start
to 15.3 MiB, triggering the unchanged 64 MiB reserve. No third attempt is allowed.
No user application or security setting was changed. WzBGTools64.exe was observed
using 12,116,406,272 RSS bytes afterward; that identifies a large consumer, not
proof it was the sole cause or authorization to terminate it.

The interrupted header is preserved as snapshot_final_retry_interrupted_header.json.
The private derived diagnostic, SQLite/journal and resource stop are retained.
Both closed receipts preserve every reservation. Exact terminal parsed-row,
duplicate and directional endpoint totals are NOT_VERIFIED; a reservation total
is an upper accounting charge, not an invented number of successfully parsed rows.
No writable recovery of the interrupted databases was attempted.

### Source and member evidence

The cached ZIP identity remains pinned to SHA-256
`fefc1fca369818baeb9206792e02a098b71b59f263064b6627b42317965e2ffb`,
164,592,563 compressed bytes. Both workers passed the pinned ZIP check before
emitting parsed-row progress; no extra source rehash or download was performed.
Remote provider byte identity remains unverified. All expected member hashes and
sizes remain in zip_member_manifest.jsonl. Best CSV completion in these attempts:

| Member | Parsed rows at EOF | Final-check EOF/hash/CRC |
|---|---:|---|
| part1.csv | 965,093 | Verified by first worker's member_complete emission after pinned checks |
| part2.csv | 965,093 | Verified by first worker at cumulative 1,930,186 |
| part3.csv | NOT_VERIFIED | Interrupted prefix only |
| part4.csv | NOT_VERIFIED | Not completed |

These refer to the full 202604-citibike-tripdata-partN.csv names. A second-attempt
prefix is not appended to the first ledger or combined into fictional EOF proof.
No source-snapshot, calendar-window or production completeness is declared.

### All seven forecast origins

The retained second-attempt diagnostic has 672 grid cells, all snapshot counts
NULL and all production counts NULL. Every April 15–21, 2026 daily 04:00Z origin
is excluded. For each of the seven origins and each direction, 24 required
weekly-history cells and 24 target-label cells are excluded because the source
snapshot is incomplete. This gives zero eligible prediction/label pairs out of
336 potential pairs. No positive trajectory or non-vacuous real-source mutation
proof exists; fixture success is not substituted. Exact per-origin exclusion
counts and the derived-file hash are in snapshot_final_retry_verification.json.
Independent derived reconciliation read no CSV rows and took 0.0921134 seconds;
one full second is conservatively charged for it.

### Resources, contracts and admission

Cumulative reserved rows: **4,067,001 / 8,000,000**, of which 2,161,000 were
new reservations in the two final-check attempts. General limit remains 500,000.
Cumulative accounted processing: **1,392.5372144 / 3,600 seconds**, including
prior 529.0489143 seconds, both observed new runtimes, one second shutdown margin
per new attempt and one second derived-reconciliation charge. Remaining
3,932,999 rows/2,207.462786 seconds are not permission for a third attempt.
Summed source-output peak bound across all four historical/new attempts is
432,893,891 bytes; add 1 MiB conservatively for final small closure artifacts,
still well below 2 GiB. All observed free-disk values exceed 10 GiB.

ADR-0007 production tests remain green; production IDs still require authentic
time-valid evidence. ADR-0008 raw-ID diagnostics remain separate. All unknown
counts stayed NULL, temporal quarantine and source provenance remained intact,
and no synthetic external replay flow, model, production metric or V1 change
was introduced. ADR-0006 remains OWNER_APPROVED_PROVISIONAL, not provider verified.
The existing bounded metadata review remains NOT_VERIFIED for historical identity
and contributing-archive/calendar coverage; no new continuous-service gate was added.

ADR-0001–0004 exact architectural directions are accepted through ADR-0009.
No additional architecture, benchmark, public-data rights, hosting/tile or release
decision is silently accepted. Full-history integrity/cohort, actual Linux runtime
and release validation retain their approved later-stage gates.

**Decision: BLOCKED, not CONDITIONAL_PASS or full PASS.** Stage 1 is not technically
admitted under the current Stage 0 gate and is not authorized. Required next step
is stable host memory plus a separately scoped additional-source authorization;
full PASS also needs historical identity, calendar coverage and production baseline
evidence. No new download or dependency installation is indicated by these failures.

Suggested continuation only after approval: "After stable memory headroom is
available, reassess whether one fresh cached-April scan fits the remaining
3,932,999 rows/2,207.462786 processing seconds. Explicitly authorize at most one
additional named attempt if feasible; do not raise ceilings, reset debt, reuse
closed outputs or start Stage 1. Preserve provisional time, production validity
and snapshot-only conditional gates. Stop with a truthful verdict."

## Completion review and final checks

Post-source commands repeated the same focused and full pytest commands recorded
above: **99 passed in 8.59 seconds**, then **112 passed in 11.37 seconds**.
No code changed after these runs. `git diff --check` passed with existing
line-ending notices only. Closure consistency checks confirmed all four historical/
new receipts closed, 4,067,001 authoritative reservations, unchanged general
limit, 24 candidate months, four manifest members and no third-attempt authority.
Raw ZIP and private SQLite/diagnostic paths remain ignored. No live Python worker,
unresolved pending file, staged change, branch switch or HEAD change was observed.

A fresh read-only Sol High reviewer inspected code, tests, contracts, closed
reports and accounting. Critical: 0. Important: 0. The reviewer supports BLOCKED,
not source completeness or admission. The author independently ran the tests and
checked the current process inventory; the reviewer did not rerun tests or read
archives/SQL. Final validation JSON records hashes and preservation scope.

Final: minor (deferred): ADR-0008's opening "Current evidence" points to its
older checkpoint, and Phase 2's final paragraph says "pending the final check".
Their current-authority headers, ADR-0009 closure, machine verdict and handoff
take precedence; this historical wording does not grant another attempt.

Final: Ruling: do not independently reread archives, reproduce EOF/RAM stops or
recover private databases after the attempt cap. Preserve pinned-worker stdout,
stop files and interrupted artifacts; exact interrupted counts remain unknown.
The cost is incomplete independent source proof, explicitly BLOCKED rather than
passed. No third source experiment is inferred from available row/time budget.

Final: Ruling: reuse the existing bounded metadata assessment and keep historical
identity/calendar coverage NOT_VERIFIED; no new authenticity or provider-timezone
claim is made. Later-stage architecture remains outside this execution; the cost
is unresolved production/later-stage gates, not a fabricated completion claim.

Final: Ruling: main-thread fresh pytest, receipt and process checks cover the
reviewer's declined runtime/test/accounting judgments. These are bounded local
checks, not a second reviewer or source experiment. No public release is claimed.

Final: Ruling: remaining source work requires stable host memory and a new explicit
attempt scope. Do not close user apps, increase budgets or install software on
the owner's behalf. The cost is that Stage 0 cannot be completed autonomously
under the exhausted authorization. The goal remains incomplete.

## Separately authorized memory-recovery execution, 2026-10-21

After the owner closed WinZip, read-only checks confirmed WzBGTools64.exe absent
and 13.39 GiB available RAM. The owner then requested "resume the goal then" in
response to the explicit request for one additional bounded cached-April scan.
ADR-0009 records this new authority; old closures and counters are not reopened.
Use fresh snapshot_memory_recovery paths, not untested recovery of interrupted
SQLite. The source archive and fixed station/origins remain unchanged.

The explicit --execute-approved-stage0-memory-recovery fixture first failed on
the absent flag (one failed, three passed). The minimal CLI branch then passed
100 focused tests in 8.44 seconds and 113 full-suite tests in 11.31 seconds. The
fixture includes all four prior reports, their accounted shutdown/closure time,
retained disk and closed receipts; no general-limit change or output reuse.

A fresh disposable same-directory writer probe passed in 0.0278072 seconds,
available RAM 14,389,821,440 bytes and free disk 139,772,919,808 bytes. No other
Python worker or WinZip process remained. Prior debt is 4,067,001 reservations and
1,392.5372144 accounted seconds. Remaining 3,932,999 rows/2,207.462786 seconds
are a tight but estimated-feasible full scan; hard ceilings remain unchanged.
The stricter 128 MiB RSS/64 MiB available-RAM guards remain active. There is no
automatic retry or additional source experiment after this one.

Source command:
`.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot --execute-approved-stage0-memory-recovery`.
Prepared execution and green fixtures are not a new source-completeness verdict.

## Memory-recovery outcome and consolidated Stage 0 handoff

Run snapshot_memory_recovery-20261020T203348 completed with tool exit0 and
PASS_SOURCE_SNAPSHOT_ONLY. Its source report is immutable, SHA-256
`1f4daa8d24def8ebabcd1d78ae455249ba24c9246f0e541dca005834cda66e10`.
It rehashed the pinned 164,592,563-byte ZIP and traversed every member to EOF,
checking exact member set, header, byte count, SHA-256 and ZIP CRC. Final members:

| Member suffix | Parsed rows | Verified SHA-256 |
|---|---:|---|
| part1.csv | 965,093 | 4708425c8614ffc956e18e99fe888f4408ef00fe1431c133f0b6f96eceda83d6 |
| part2.csv | 965,093 | 28850681a43eabf1ab54c3c81c2c9c920217d98f82e946cefaf9de601c4559c1 |
| part3.csv | 965,093 | b9c4f16179497ae3a998b22c0e2d8bbfd997bdba02831bcd429ffc3e2b8a0024 |
| part4.csv | 965,092 | 50aeff55d9d690f467831956c6b55fa203149e5b7b98fceba6a80a09fa357879 |

Full names are 202604-citibike-tripdata-partN.csv. Sum: **3,860,371 parsed and
unique rides**, exact duplicates 0, conflicting duplicates 0, missing ride IDs 0,
malformed rows 0. All four current counts now populate the source manifest/schema
matrix and April inventory. No other month's integrity was promoted to PASS.
The local pinned ZIP was accepted; provider remote-byte identity remains unverified.

### Independent endpoint and quality-ledger reconciliation

Read-only SQLite COUNT and category/time-group aggregates independently matched
the source report. Endpoint denominators use unique rides, not raw duplicate rows.
The two directions remain independent; raw IDs are not historically verified IDs.

| Snapshot endpoint category | Departures | Arrivals |
|---|---:|---:|
| Selected raw ID 5276.04, whole snapshot | 7,928 | 7,974 |
| Other nonempty raw IDs | 3,850,504 | 3,841,899 |
| Unassigned endpoints | 1,939 | 10,498 |
| Assigned endpoints quarantined for time/duration | 0 | 0 |
| Unique source endpoints | 3,860,371 | 3,860,371 |

The private quality ledger has 15,902 selected-ID entries and 12,437 unassigned
endpoint entries with provenance. Its 18,472 arrival/9,867 departure entries all
have UNAMBIGUOUS timestamp status. Those are quality-ledger population counts,
not a historical-validity assertion. April's zero quarantines do not replace
the retained authentic November/March and synthetic DST uncertainty tests.
No unknown ID was guessed from names/coordinates; no endpoint was admitted as an
external replay flow. The production-target validity guard remains unchanged.

### Positive real-source diagnostic and leakage proof

All seven predeclared April 15–21 04:00Z origins qualify. Each has exactly 24 leads
for departures and 24 for arrivals, with no rejected origin: **336 eligible
prediction/label pairs**. The private file
data/v2/stage0/snapshot_memory_recovery-20261020T203348/diagnostic_origins.json
contains every trajectory and the 672-cell UTC grid, SHA-256
`d2ee8fa3d2756794ae1031a6a8d93ab2446d2d3d07e64610ae9304d39f6e16b9`.
It remains ignored/private; no source-derived CSV or observed station-hour pack
was newly published. The source report exposes only provenance and aggregate proof.

Independent arithmetic verifies each prediction equals the complete bucket at
origin + (lead - 1) hours - 168 hours, strictly before its origin. Every target
label matches its separately indexed snapshot cell. All 336 target labels were
actually mutated and the baseline predictions remained unchanged. Production
counts are NULL in all 672 cells: this is not verified production evaluation,
forecast skill, observed inventory, unmet demand or operator performance.

### Resource accounting and artifact boundaries

Final cumulative reservations **7,931,001 / 8,000,000** include all prior failures,
3,864,000 new reservations and 3,629 unused final-scan reservations, never refunded.
General limit remains 500,000. Source worker runtime **959.4773534s**; cumulative
worker/debt processing **2,352.0145678s**. Independent post-source checks took
1.0963282s; conservatively charge 2 seconds including startup/closure, giving cumulative
**2,354.0145678 / 3,600s**. No CSV rows were reparsed for independent verification.

Worker peak RSS **75,059,200 bytes** including processing children; minimum
available RAM **14,158,327,808 bytes** and minimum free disk **139,342,815,232 bytes**.
New source-output peak 442,833,299 bytes, retained prior charge 432,893,891, cumulative
bound 875,727,190 plus 1 MiB for final small metadata. Post-check RSS 38,670,336 bytes
and disk 437,246,528 were lower than the source-worker peaks. All hard safety limits
passed; no full-history resource/engine suitability is inferred. The old 20,000-row
Pandas/Polars comparison remains historical, not a full-member engine benchmark.

No new download, substantial model training, PostgreSQL write, dependency/security
change, raw publication, Stage 1, staging, commit, push or merge occurred. WinZip
was closed by the owner; the Python zipfile probe neither needs nor starts it.
Raw ZIP, SQLite ledgers/journals and trajectories remain local/ignored. Existing
artifact-specific rights, MIT-versus-third-party-data distinction, zero-recurring
static direction and account/tile/public-pack release gates are unchanged.

### Formal decision and required conditions

**Stage 0: CONDITIONAL_PASS under approved ADR-0008, not full PASS.** The completed
positive source snapshot and all other applicable representative Stage 0 gates
support conditional admission. The machine verdict maps master hard criteria
a–i to evidence and scope. ADR-0001–0004 exact architectural directions are accepted
through ADR-0009; benchmark or public-release checks are not thereby passed.

Full PASS still needs (1) authentic time-valid historical station identity,
(2) contributing-archive/calendar-window completeness and (3) a positive eligible
production-target baseline. The existing bounded official metadata assessment
remains NOT_VERIFIED for those questions; current GBFS, nonempty raw IDs, filenames,
zero missing observations or source-snapshot completeness are not substitutes.
Provider timezone verification remains false under OWNER_APPROVED_PROVISIONAL.

Resolve these production conditions before affected Stage 3 forecasting/evaluation
artifacts or Stage 4 modeling. Stage 1 exhaustive integrity, Stage 2 identity/cohort,
full-backfill engine/resource checks, Linux/CI execution and Stage 7/8 release gates
retain their approved responsibilities. Stage 1 is technically conditionally ready
for a separately approved bounded scope, but it has not started and is **not
authorized**. Stop here; remaining 68,999 rows/1,245.985432s are not another grant.

Post-source regressions: **100 focused passed in 8.43 seconds; 113 full-suite in 10.53 seconds**.
The source runner and timestamp helper hashes matched their pinned execution
versions. No further source processing or architecture rewrite is needed to
re-prove this completed diagnostic. Final preservation/index/review checks follow
in the validation JSON; original failed attempts remain unrelabelled.

### Final independent review and preservation

The fresh read-only review found no Critical, Important or actionable Minor issue.
It checked current code/test/report hashes, all five receipts, accumulated budgets
and the scoped ADR-0008 conditional decision. No additional amendment is required.
It did not independently execute source/SQL/tests or judge historical identity,
calendar coverage, full-history resources, Linux or public-release clearance.
Those limits are accepted: the main thread performed the independent read-only
source reconciliation and post-source tests above; remaining production/release
claims stay explicitly unverified. No additional source execution is justified.

Final main-thread checks passed: five CLOSED_NO_RETRY receipts; unchanged 500,000
general and 8,000,000 exception limits; pinned source/code hashes; consistent
manifest/schema/inventory totals; 24 candidate months with only April promoted;
no Python/WinZip worker or pending file; ignored private source/derived evidence;
empty Git index; unchanged V1 protected paths; and `git diff --check`.
The artifact checksum index is refreshed and verified in the closure validation.
All edits remain unstaged and uncommitted on `stage/0-admission` at `f8b86c7`.
