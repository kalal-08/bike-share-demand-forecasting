# Stage 0 budget-writer fix and remaining verification

## Scope and outcome

The owner instructed autonomous execution of the latest remaining-fixes prompt
without repeated routine approval pauses. That prompt explicitly limits this
task to writer fixes, synthetic tests, contract reconciliation and a real-source
proposal. No archive rows were read, no limits were increased, and no later stage
was started. Branch `stage/0-admission`, HEAD `f8b86c7`; existing work preserved.

**Writer result: PASS_SYNTHETIC_ONLY. Stage 0 verdict: BLOCKED.** The tested
failure handling is improved; actual future source-run success is not established.

## Observed mechanism versus unverified cause

Both real failures were Windows replacement denials. The latest denied replacing
the authoritative budget, so source processing stopped before decoding a new
batch. The prior implementation attempted each replacement once. A temporary
reader holding the real budget file reproduces this mechanism on Windows.

Read-only permission inspection in the preceding task found inherited FullControl,
non-read-only files and Controlled Folder Access disabled. That does not identify
the process or condition responsible during the real failures. No antivirus,
ACL, administrator-mode, installation or security-setting change was made.

## Minimal correction

`scripts/stage0_snapshot.py` now writes one exclusive `.pending` candidate,
flushes and fsyncs its contents, then attempts atomic replacement. Only Windows
sharing/access-denial replacement errors 5/32/33 receive bounded backoff, for at
most two seconds. Retries reuse identical bytes and never reserve another batch
or read another source row. Other I/O failures remain immediate visible failures.

The budget checks its expected prior state after acquiring the exclusive pending
path, preventing cooperating stale writers from overwriting newer debt. Existing
pending evidence is preserved, including incomplete files; it is never automatically
promoted or overwritten. A pending file is a proposed state, not proof of a valid
reservation. An uncertain successful replacement is recognized by exact readback
instead of charging twice. Failed writes do not advance the in-memory budget or
permit decoding. Limits and counts must be valid integers; zero/invalid parser
batch sizes cannot bypass charging.

These rules coordinate this snapshot writer; legacy helpers and external writers
are not converted into a concurrent storage system. Keep the existing one-writer
execution rule. File syncing improves persistence but is not an independently
verified power-loss guarantee for filesystem rename metadata.

Independent review identified one Important issue: the watchdog could wait on
the emergency report's disk I/O before terminating. A new subprocess test first
reproduced a stalled writer. The correction gives a daemon evidence writer a
bounded 50 ms join, then exits 124 regardless of failed or stalled report I/O.
Emergency evidence is best effort; termination does not depend on it. No other
Critical/Important finding was reported in the scoped review. The reviewer did
not rerun tests or inspect source data; the post-review regression was run by
the implementer rather than claiming a second independent review.

## Test-first evidence

- Initial five writer regressions failed against the old implementation: released
  reader, identical candidate retry/sync, persistent denial timing, stale writer
  and interrupted-candidate preservation. They passed after the minimal patch.
- Six additional cases exposed missing integer-state checks, zero-batch charging
  and watchdog exception handling; these were fixed. Uncertain-success and disk-full
  cases verify exact state and no decoding.
- The independent review's stalled emergency-writer regression failed with a
  subprocess timeout before the bounded-join correction.
- Actual Windows held-reader tests cover release after 0.05, 0.15 and 0.35 seconds.
  Permanent denial stops within the bounded retry window with zero decoded rows.

Final commands:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short
.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short
```

Results: **94 focused tests passed in 8.14 seconds; 107 full-suite tests passed
in 12.00 seconds**, both exit 0. This includes 16 additional parameterized cases
relative to the preceding 78/91 checkpoint. All source fixtures were synthetic
temporary files; no real source-processing allowance was consumed.

## Why another full restart is not justified under current limits

Existing immutable evidence establishes only member 1's 965,093 rows. The other
three full row counts remain NOT_VERIFIED. Total uncompressed bytes are
753,543,600; the first member is 188,712,300 bytes. Applying that member's
bytes-per-row ratio suggests approximately **3.85 million rows** for the archive,
not a verified count. Only **3,093,999** reservations remain under the closed
5,000,000 ceiling. The interrupted-run rate also suggests roughly 24 minutes for
a fresh full scan before the new fsync overhead, while only 1,270.95 processing
seconds remain in the shared 30-minute envelope. These are cautionary estimates,
not proof that a particular scan must exceed its bounds.

The partial SQLite ledger is not an implemented, tested resume checkpoint. Its
in-memory counts/masks and partially examined-member cursor cannot simply be
assumed recoverable. Reusing the verified first member without a tested complete
state-reconstruction protocol would weaken reconciliation. No resume framework
or extra source precheck was added.

## One proposed real-source experiment — not executed

The simplest next experiment is one fresh corrected-code scan of the same pinned
cached April archive, all four members, station `5276.04`, both directions and
April 15–21 daily origins at 04:00Z. Preserve both failures and use new attempt
paths. Reuse existing timestamp/baseline/quality contracts; no fitting, downloads,
PostgreSQL writes, station substitution or Stage 1.

To avoid knowingly proposing a likely undersized restart, this would require a
separately recorded resource amendment: cumulative parsed-row ceiling 6,000,000
including the unchanged 1,906,001 debt, and total source-processing ceiling
40 minutes including the prior 529.0489 seconds. Cap the new run itself at
30 minutes; aggregate RSS <=2 GiB, cumulative additional disk <=2 GiB and free
disk >=10 GiB remain unchanged. These are proposed bounds, not active settings,
approval or a guarantee of completion. Stop once on any limit, integrity failure,
unreconciled records or lack of an eligible origin; no automatic new experiment.

Current budgets were deliberately not edited. This task's no-source-processing
restriction remains in force even though routine implementation decisions were
delegated. An owner resource amendment is materially different from a routine
approval pause; it must not be invented by the executor.

## Remaining admission conditions

Reuse `final_metadata_review.md`; no repeated broad research was performed.
Full PASS still needs authentic time-valid evidence for station `5276.04`, an
established contributing-archive/cross-month coverage rule, and a complete positive
production-target baseline with both directions/all 24 leads. Missing source
remains NULL, timestamp ambiguity remains quarantined, and source-snapshot scope
never proves historical identity or calendar completeness.

ADR-0008 can support CONDITIONAL_PASS only after a positive complete snapshot and
all other applicable decisions. The canonical register still needs exact recorded
acceptance of the remaining ADR-0001–0004 choices: full trajectory, synthetic
inventory/disclosure, conditional local analytical store and finite zero-recurring-
cost static interaction. Implementation delegation is not provider evidence or
permission to alter scientific definitions. Approved exhaustive-history, cohort,
Linux-execution and public-hosting gates remain later-stage requirements.

No code correctness test can substitute for these source/decision conditions.
Stage 0 remains BLOCKED; Stage 1 remains unauthorized. Historical source reports
and current cumulative reservations are unchanged.

## Final preservation check

Compared with 114 pre-edit nonignored files, eight changed, two were created,
106 remained unchanged and none were removed. The exact paths and current
executable/test hashes are in `budget_writer_fix_validation.json`. Actual budgets,
source-byte accounting, immutable source/metadata reports, V1 code/metrics/tests,
original Stage 0 helpers, dependencies and CI remain unchanged. JSON, whitespace
and stage-boundary checks passed; index empty, branch/HEAD unchanged, zero Python
workers and no unresolved pending files. Dates use UTC; final local verification
crossed into 2026-10-21 in Asia/Kolkata.
