# May source-once verification: runtime boundary

Outcome: **BLOCKED — no new source-once May acceptance; June not started.**
Existing legacy April/May/June snapshots and accepted April source-once pilot
remain preserved. Stage 0 remains CONDITIONAL_PASS; Stage 1 is IN_PROGRESS;
Stage 2 has not started. The active goal is not complete.

## Preserved progress

- Complete 525,844,480-byte May identity authenticated against its descriptor,
  source proof, library accounting and pinned April parent. Identity SHA-256:
  `0fce65626cb6e3051c9cb9ae010cc55d7af6b7385686ad399460fa5d30d8b9d4`.
- One initial identity build only; zero raw CSV reads, downloads or new source-row
  reservations. The cumulative source-row allowance remains 22,516,000.
- The sampler lock was reproduced/tested/deployed without weakening ceilings.
  Seven focused checks and 27 relevant regressions passed; no new full-suite or
  V1 rerun is claimed.
- Original code, accepted snapshots, all failed reservations and both recovery
  closures remain retained. Nothing was deleted, staged, committed or pushed.

## Exact stopping condition and accounting

The identified recovery process was stopped at 14,271.560534799937 actual charged
seconds. The last 128.43946520006284 seconds were reserved for required handoff
inside the unchanged 14,400-second May grant; all reserved time remains charged.
No counter reset, refund or borrowing June's allowance occurred.

Recovery used 1,708.5347211000044 seconds with no completed independent identity
verification proof. Exact four-projection comparison has not produced a durable
range, and output authentication, public cache verification and final admission
remain outstanding. A completed identity is not an accepted collection.

Windows process statistics at stop report 588,275,712-byte peak working set,
20,592,558 logical read operations and 74,039,860,091 logical read bytes. These
are operating-system I/O counters, not downloaded bytes or measured physical
disk throughput. Unsaved in-memory guard disk counters are NOT_CAPTURED; do not
invent historical temporary-storage peaks. The private attempt-003 closure
contains the raw counters and retained checkpoint references.

This is a runtime/verification-capacity boundary, not a demonstrated source-data
integrity defect. No integrity error or failed numerical comparison was observed,
but incomplete checks are not PASS.

## Smallest proposed next decision — not authorized

Approve at most **300 additional May-only diagnostic seconds**, with zero CSV
reparsing, downloads, identity rebuilds or increased physical limits. Use bounded
synthetic/retained-state diagnostics to separate SQLite lookup, Parquet layout
and resource-sampling costs, and test resumable independent-verification proof
granularity. Preserve original verifier lineage and every failed charge.

This proposal does not authorize another full verification attempt. Its output
must be a measured remaining-work budget and recovery design before a larger
runtime request. There is no defensible precise completion estimate while the
unfinished verifier has no durable partition-progress proof. Routine fixes stay
within the eventual approved diagnostic scope; scientific gates remain intact.

After May acceptance, June may continue under its existing unchanged grant.
Until then, neither June nor the remaining 21 months can execute. The updated
`remaining21_execution_plan.md` records preliminary measured migration limits,
the missing new-archive adapter, rolling-queue design and unproven budgets.
The cleanup proposal remains dry-run only; no deletion is authorized.

## Closeout validation

Fresh small-manifest hashes still match accepted reference pins for legacy April
(`ce1429dd...`), May (`9cdda665...`), June (`d5d42f24...`) and the accepted April
source-once pilot (`1822faed...`). Large output authentication was not repeated.
The worker handle returned terminal exit code 1 after the recorded owned stop;
process inspection found no remaining source-once worker. Branch/HEAD remain
`stage/0-admission` / `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`.
The index is empty; tracked V1 source, original tests, SQL, requirements and CI
have no diff. `git diff --check` passed with existing Stage 0 CSV line-ending
warnings. All current work remains unstaged and uncommitted.
