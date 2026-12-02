# ADR 0009: Final bounded Stage 0 execution and reaffirmed architecture

Status: Accepted by the owner on 2026-10-21 (Asia/Kolkata), by instructing
implementation of the submitted final-verification prompt with its audit
corrections. This authorizes Stage 0 only, not Stage 1, Git mutations or release.

The cumulative April verification exception is now at most 8,000,000 reserved
parsed rows and 3,600 accounted processing seconds, including existing debt of
1,906,001 rows and both stopped source runs totaling 529.048914300045 seconds.
The general 500,000-row limit is unchanged. Keep aggregate processing RSS <=2 GiB,
cumulative additional experiment disk <=2 GiB including retained failures, and
free disk >=10 GiB. Charge rereads, rejects, failed/unused reservations and every
new source hash/parse/reconciliation command. Do not refund or reset history.
Offline synthetic tests and documentation work are reported separately from the
source-processing clock.

Prefer one new isolated full scan of the pinned cached April ZIP. At most two
bounded attempts are allowed, but a second requires an identified recoverable
failure and evidence that remaining rows/time/disk suffice. This is not permission
for two automatic full restarts. Stop after success or exhaustion. Preflight uses
disposable files in the same directory, not edits to closed receipts. Preserve old
reports and use new attempt-specific outputs; do not download adjacent archives.
Official metadata checks remain bounded and read-only, <=2 MiB/response with
<=30-second timeouts and no indefinite provider wait.

The owner reaffirms the canonical ADR-0001–0004 directions: complete origin-safe
1–24-hour trajectories; synthetic inventory with no observed-stock/real-ROI claim;
local Parquet/Polars/DuckDB analytical processing, conditional on the existing
benchmark gates, with PostgreSQL retained only where useful; and a functional
finite static frontend with zero mandatory recurring cost. These exact directions
are accepted through this record even though standalone ADR-0001–0004 Markdown
files are not maintained here. This does not approve additional unreviewed choices,
claim benchmarks passed or grant deployment/data-publication rights.

ADR-0008 remains unchanged: execute the SOURCE_SNAPSHOT_ONLY path independently
of unresolved production station validity/calendar coverage. Production counts
remain NULL/ineligible where evidence is absent. A positive complete snapshot can
support CONDITIONAL_PASS after other applicable requirements pass; full PASS still
requires authentic historical identity, contributing-source coverage and a positive
production-target baseline. Unknown service state is distinct from identity and
does not become a new continuous-operation gate. This record changes execution
limits and documented acceptance, not the scientific target or timestamp policy.

No training, PostgreSQL writes, dependency/security changes, staging, branch
changes, commits, pushes, merges, deployment or Stage 1 are authorized. Final
report must distinguish execution outcome, Stage 0 verdict and Stage 1 authority.

## Execution closure

Both permitted final-check attempts stopped on host available-RAM reserve, despite
worker RSS remaining below its stricter 128 MiB cap. The second start followed the
owner's "check now" response and a 1.176 GiB available-RAM preflight, but available
RAM fell to 15.3 MiB during the run. Both receipts are closed. No third attempt is
authorized by this ADR, even though row/time budget remains. Current evidence is
`../../artifacts/v2/stage0/admission_final_execution.md` and its validation JSON.
Stage 0 remains BLOCKED; no complete snapshot or positive baseline exists.

## Separately authorized memory-recovery attempt, 2026-10-21

After closing WinZip, the owner asked to "resume the goal then" in response to
the explicit request for one additional bounded cached-April scan. This authorizes
exactly one new named attempt, not reopening either closed attempt or granting
an automatic retry. The prior two-attempt closure above remains historical fact.

Fresh preflight observed 13.357 GiB available RAM and no WinZip background process.
The probe does not depend on WinZip: Python zipfile streams 1,000-row batches.
Use new snapshot_memory_recovery report/receipt/private paths and charge all four
preceding attempts. Existing debt is 4,067,001 reservations and 1,392.5372144
accounted seconds. The unchanged 8,000,000-row/3,600-second ceilings leave at most
3,932,999 rows and 2,207.462786 seconds. Estimated full scan size is approximately
3.85–3.86 million rows, not a guaranteed count; unused reservations remain charged.

The existing RSS, available-RAM, disk and free-space safeguards remain unchanged.
Keep all prior evidence, no downloads or identity/coverage assumptions, and no
Stage 1, training, PostgreSQL writes, dependency/security or Git changes. Stop
after this attempt and record its actual outcome. A positive snapshot supports
only the existing ADR-0008 conditional route, not full production PASS.

### Memory-recovery result

The single additional attempt completed all four pinned members and 3,860,371
unique source rows. Seven fixed origins/336 prediction-label pairs passed the
snapshot-only baseline and future-mutation checks. Independent read-only ledger
and UTC-week verification passed. Stage 0 is now CONDITIONAL_PASS under ADR-0008,
not full PASS; historical identity/calendar/production-baseline conditions remain.
The receipt is CLOSED_NO_RETRY at 7,931,001 cumulative reservations. No further
source attempt, Stage 1 or Git mutation is authorized by this result. Prior
blocked outcomes above remain historical evidence, not the current verdict.
