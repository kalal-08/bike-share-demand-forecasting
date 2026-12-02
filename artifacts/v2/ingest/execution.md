# Stage 1 implementation and initial-batch execution

## Authority and preserved checkpoint

The owner explicitly authorized the audited Stage 1 kickoff: implementation and
one cached-April batch only. Stage 0 remains CONDITIONAL_PASS under ADR-0008.
Stage 2, downloads, dependency changes, PostgreSQL writes and Git mutations are
not authorized. The initial batch has independent 5,000,000-row/3,600-second,
2 GiB aggregate RSS/4 GiB disk limits, 10 GiB disk reserve and the approved
1 GiB preflight/512 MiB runtime available-RAM safeguards.

Verified branch: stage/0-admission; HEAD: f8b86c7141642e7b3f51451bd76b1e5b291ab07b.
Pre-change hashes and backups of the three shared handoff documents are in
Git-ignored data/v2/stage1/checkpoint-20261021-initial/. Existing raw/private
Stage 0 files, counters, reports and source helpers remain unchanged.

## Implementation sequence

1. Typed contracts, canonicalization and safe archive fixtures (RED, then GREEN).
2. Disk-backed duplicate reconciliation, Parquet, cache/recovery and CLI fixtures.
3. Focused/full regressions, resource preflight and one authentic ingestion.
4. Independent Parquet verification, zero-reparse cache hit and final review.

## Preflight rulings

- Ruling: stay on the current dirty branch and preserve file-level backups;
  the owner explicitly forbids branch/Git changes. No worktree is created.
- Ruling: use a JSON registry with the standard library; installed PyArrow,
  DuckDB and SQLite cover this batch without adding dependencies.
- Ruling: reuse Stage 0 timestamp classification and resource/write primitives
  unchanged. Production station validity remains unresolved, not inferred from
  raw IDs. Accepted canonical structure does not imply production eligibility.
- Ruling: canonical trip storage is target-independent. Endpoint quality carries
  the current target lineage; target/mapping changes do not invalidate unrelated
  raw/canonical transformations. Tests must exercise actual cache selection.
- Ruling: use a bounded SQLite identity ledger and staged Parquet, then reconcile
  conflicts before publication. This avoids retaining large raw JSON payloads
  in SQLite and prevents a late conflicting ID from leaving an accepted first row.
- Ruling: the user explicitly overrides skill workspace/commit/branch defaults;
  this durable execution record replaces Git-based task bookkeeping.

## Progress

Checkpoint preservation completed. Source processing has not started.

Task 1: complete. Archive/canonical/DST fixtures first failed because Stage 1
modules were absent (16 failures), then passed (16 tests). Existing timestamp,
CSV hashing, writer and resource primitives were reused without editing Stage 0.

Task 2: implemented and under validation. Disk-backed deduplication quarantines
all conflicting occurrences before publication. A deliberately damaged endpoint
output exposed publication-before-verification; the regression was observed RED
and fixed by verifying the candidate before its commit marker. An altered
manifest exposed a missing acceptance anchor; a durable manifest SHA closes it.
Nonfinite/bool elapsed counters were observed failing and now preserve corrupt
accounting without processing. The current 43 Stage 1 fixtures pass.

Ruling: existing environments are intentionally separate. A bare full-suite
attempt in .venv-v2 failed collection at test_load_trips (missing dotenv); a bare
full-suite attempt in .venv failed at tests/v2/test_ingest (missing DuckDB).
Neither environment was changed. Run all 113 existing tests in .venv with
--ignore=tests/v2, and the V2 environment with the explicitly reported
--ignore=tests/test_load_trips.py exclusion. Their union covers the complete
test set without pretending a single-environment full run passed.

Ruling: DuckDB uses one thread, 512 MB managed memory and at most 1 GB spill,
within the independent 2 GiB process-tree RSS/4 GiB disk watchdog. A small spill
cap must not unnecessarily break a complete-month reconciliation. SQLite is
bounded separately and all private Stage 1 directories, including backups and
retained failures, are included in disk monitoring.

Task 2: complete after review fixes. The fresh static reviewer found three
Important issues: host-zone-dependent TIMESTAMPTZ truncation, count-preserving
provenance corruption escaping verification, and an unauthenticated direct
verification API. Five regression cases were observed RED, then GREEN. DuckDB
is now explicitly UTC; exact occurrence/direction/retained-provenance coverage
is verified; standalone verification requires COMPLETE accounting, an accepted
manifest SHA and an explicit caller guard. The guarded CLI owns real-source
verification and cumulative time charging. A further count-preserving partition
swap was observed RED and fixed. Independent Arrow metadata/count/null/type and
bounded UTC-conversion samples supplement DuckDB reconciliation.

Final: minor (deferred): end-to-end target/mapping cache selection belongs to
the downstream mapping interface. Here target-independent key behavior is
tested, incompatible parser-policy reuse is refused, and real canonical-cache
selection is covered without inventing Stage 2 mappings.

Final: Ruling: the reviewer did not inspect real source, outputs, resources,
cache execution, Linux or public rights. Main-thread guarded execution will
provide source/output/resource evidence; Linux, full history and public rights
remain unverified/later gates. No independent review of those claims is implied.

Pre-source checks after fixes: 49 Stage 1 tests passed in 15.85 seconds;
158 V2-environment tests passed in 26.22 seconds, explicitly excluding the four
V1 loader tests already covered by the 113-test legacy run (10.57 seconds).
There is no passing bare single-environment full-suite claim. Resource preflight
observed over 11 GiB available RAM, over 124 GiB free disk, no Python/WinZip worker,
and an unused initial namespace. Commands and final execution results follow.

Ruling: charge two extra seconds per source operation for interpreter/CLI
startup and final report I/O, in addition to measured guarded runtime. These
reservations are conservative and are never refunded.

Task 3: running. The final code/registry hashes are pinned in authorization.json.
The post-margin fixture run passed 49 tests in 16.40 seconds. Preflight found
12,854,493,184 bytes available RAM, 133,993,680,896 bytes free disk, a 164,592,563-byte
cached ZIP and zero drift in all 129 preexisting files. The guarded ingest command
started as session 37977. No metadata-audit command was run on real data first;
archive hashing/admission occurs inside the same charged source operation.
Do not read/rewrite active accounting or launch a second source worker.

## Terminal initial-batch result — BLOCKED

Session 37977 exited 1 after 1,319.224617 seconds wall-clock. Durable accounting
is FAILED_NO_RETRY, with 3,864,000 reserved rows and 1,320.6988183999201 charged
seconds (including the startup margin). No accepted manifest or public ingestion
report exists. The writer lock was released and no Python worker remains.
Stage 0 budgets and all original source evidence remain unchanged.

The last stdout checkpoint is 3,800,000 parsed rows / three member EOFs. The
traceback is inside final candidate provenance verification, after the executed
runner's complete-member/hash/CRC loops, duplicate finalization and candidate
Parquet writes. Thus completion of that earlier control path is inferred from
the traceback, not a separately persisted all-member success receipt. Exact
candidate counts and terminal member evidence remain unverified for admission.
Do not substitute Stage 0's 3,860,371 verified rows for fresh Stage 1 evidence.

Observed cause: DuckDB's archive-wide exact-provenance hash join exhausted its
internal 1 GB temporary spill cap (953.5/953.6 MiB). This is an implementation
resource limit, not evidence of source corruption or missing packages. The
approved 2 GiB RSS/4 GiB disk watchdog did not terminate the run; exact final
peaks were not saved. A read-only sample observed a 1,398,554,624-byte worker peak;
retained private bytes after closure were 1,974,734,826. These are observations,
not complete peak measurements. Original accounting/error/Parquet/staging/SQLite
files are preserved; executed code is backed up under checkpoint/executed_src/.

## Synthetic-only correction after closure

The unbounded provenance join was extracted unchanged and reproduced an OOM
with 40,000 wholly synthetic records under 16 MB memory/1 MB spill. The fix
compares both sides in bounded ordinal ranges, retaining exact key/content
comparisons, unique-population and out-of-range safeguards. The same constrained
test then passed and still detected a deliberately changed provenance value.
No memory/disk ceiling or scientific gate was increased or weakened.

A separate regression exposed the CLI's uncaught DuckDB resource exception.
It now returns a structured nonzero error. Both corrections were RED-to-GREEN.
No real ZIP, CSV, Parquet or SQLite content was read or reprocessed after the
failed attempt; only accounting, file metadata and code were inspected.

The new verification code is NOT the code that generated the retained candidate.
authorization.json pins the executed version; the private executed_src backup
preserves it. Do not pretend a new parser hash regenerates or authenticates old
outputs, and do not invoke ingest again against the closed namespace.

Task 3: blocked pending separately authorized verification-only recovery.
Task 4: authentic cache-hit/publication/handoff PASS not achieved. Fixture success
does not close the real-data gate. The current corrected code has not been tested
on the retained authentic candidate.

## Final synthetic validation and subsequent cache audit

After the two post-failure corrections, the existing V2 environment passed all
51 new tests in 19.12 seconds. The V1 environment passed all 113 prior tests in
11.42 seconds. V2 passed 160 tests in 29.02 seconds with the four dotenv-dependent
V1 loader cases explicitly excluded and covered by the V1 run: 164 distinct cases
in the union. No unified single-environment or Linux/CI PASS is claimed.

The owner then requested an audit of V1 originals and local caches before any
download. A separate read-only byte/header audit found April, May and June raw
ZIPs. It rechecked April's identical accepted ZIP hash, reused its closed Stage 0
member receipt and verified May/June member EOF/CRC/SHA and schema compatibility.
No source trip rows were parsed, no files extracted and no network request made.
The first successful stdout was truncated; one bounded repeat retained the full
receipt. Cumulative measured audit time: 11.1540182 seconds. This local audit does
not reopen or reset the failed ingestion allowance or authenticate its candidates.

The new source_inventory.json tracks exactly 24 unique target months: three
full originals cached and 21 full archives required. May/June row-level quality,
provider byte authentication and all calendar coverage remain unverified.
Original V1 outputs are not reused as ground truth. The original Stage 0 inventory
and other closed receipts remain unchanged rather than retroactively rewritten.

Current status/handoff records now replace the stale running-worker instructions
with the terminal BLOCKED result. initial_failure.json pins executed versus
corrected source hashes; all executed-source backup hashes match authorization.
No retry, cache hit or candidate publication occurred. Stop pending a separately
authorized verification-only recovery proposal; do not start another month.

## Owner-approved single verification-only recovery

The owner explicitly approved Option 1 and repeated the exact safeguards:
preserve original failed evidence/ceilings, no CSV trip-row reparse, downloads,
accounting reset or other months, one zero-reparse reuse check, fail closed, then
stop before Stage 2 or Git actions. recovery_authorization.json records that grant.

The narrow recovery module owns the new lifecycle rather than weakening the old
ingest state machine. It checks executed-code hashes and AST equivalence outside
the changed verifier, reconstructs the exact original snapshot key, compares all
retained raw fingerprints against the accepted Stage 0 ledger, independently
revalidates every typed canonical row and reconciles exact retained/quality values.
It copies only unchanged, verified candidate Parquet bytes into a new namespace,
uses the existing manifest verifier/publication helper and exercises one fresh
authenticated cache read. It never invokes source CSV decoding or rebuilds outputs.

Eight synthetic recovery cases passed, including Unicode fingerprint normalization,
corruption, changed recipe/accounting and publication/cache failure. The CLI opt-in
regression was RED before implementation. Current verification: 60 focused passed
in 28.84s, 113 prior in 12.26s, 169 V2-env in 41.85s; 173 distinct cases. Metadata-only
preflight reproduced the original 8ee2944109fd661e16caac1702a4d7c627281ae6a77496a9c2df949b05202de8 key.

Started once: .venv-v2/Scripts/python.exe -B -m src.v2.cli recover-ingest
--execute-approved-april-recovery --report artifacts/v2/ingest/recovery_result.json.
Live session: 92349. No other source operation is authorized or launched. The
original limits/counters and failed-state anchor remain unchanged; the new receipt
carries forward the failed clock plus the conservatively reserved cache-audit time.

## Terminal recovery decision — BLOCKED, no retry

The fresh static review found no Critical issue, two Important issues and one
Minor issue; recovery_review.md records their exact disposition. The controller
stopped session 92349 before publication when acceptance-time reference provenance
could not be demonstrated. The last printed transform checkpoint was 3,800,000;
there is no final count, accepted manifest or cache result. The terminal handle
exited 1 and the process disappeared. The interrupted ACTIVE recovery accounting
was preserved, not relabelled or reset. recovery_closure.json is its terminal
addendum, including a conservative 633-second charge and 2,013.6988183999201 total
seconds under the unchanged 3,600-second ceiling. CSV reservations remain 3,864,000.

Executed source was copied into ignored checkpoint-20261021-recovery-executed
before correction. The original grant still pins that version. Subsequent changes
are synthetic only: mandatory acceptance-time ledger hash, provisional publication
through the cache check (including abrupt-exit protection), and exact FALSE replay
flags. All three review defects were reproduced RED. The focused suite then passed
63 tests in 34.54s; bare V2 full-suite collection still failed for missing dotenv.

The older stored ledger hashes are for different partial/failed folders; they do
not pin the accepted full-memory-recovery ledger. No current hash was backdated.
No real candidate verification, cache check, rebuilding, source parsing or download
was restarted. The one approved recovery attempt is consumed. Stop with Stage 1
incomplete/BLOCKED; Stage 0 remains the accepted CONDITIONAL_PASS.
