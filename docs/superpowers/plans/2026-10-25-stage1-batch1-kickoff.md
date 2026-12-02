# Citi Bike V2 — Stage 1 Batch 1 Kickoff Plan and Execution Prompt

> **For agentic workers:** Use superpowers:executing-plans if this prompt is subsequently approved for execution. Complete the checked tasks in order. This document alone grants no execution, download or deletion authority.

**Goal:** Implement minimal reusable queue wiring and accept November 2024 through February 2025 sequentially, including verified post-acceptance scratch cleanup and a final batch handoff.

**Architecture:** Reuse the accepted October source-once pipeline, immutable monthly objects and manifest-pinned identity generations. Use one active month and no prefetch for this first queue batch. Preserve the nine-stage roadmap and every accepted generation.

**Tech stack:** Existing Python environments, Parquet, SQLite, installed verification libraries and existing Windows exact-file cleanup helpers. No new dependencies.

**Spec:** `artifacts/v2/ingest/remaining20_execution_plan.md`, canonical Stage 1 F/C2/P2, ADR-0010, October evidence and `october_reporting_corrections.json`.

## Status and authority

Drafted on 2026-10-25 as **PROPOSED — NOT AUTHORIZED OR STARTED**.
Subsequently owner-approved and executed under `batch1_authorization_v1.json`
and the separate February-only recovery authorization. All four months and
registered cleanup passed SOURCE_SNAPSHOT_ONLY admission; final report and
validation are under `artifacts/v2/ingest/batch1_*`. The original proposed
resource table below is retained; the versioned execution grants govern actual
authority. No Batch 2 or Stage 2 execution is authorized by completion here.
The resource limits below are a proposed new Batch 1 grant, not approval inherited
from October or activation of the full remaining-20 proposal. Sending the execution
prompt below with explicit approval activates only its four-month scope.

## Global constraints

- Repository: `C:\Users\BIT\Documents\Repo\bike-share-project\bike-share-demand-forecasting`.
- Expected branch: `stage/0-admission`; HEAD: `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`.
- Accepted months: October 2024 and April–June 2026; do not reparse them.
- Expected inherited reservations: 27,672,000; verify the durable records first.
- Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.
- Preserve V1, private evidence, failed accounting, original executed code and all accepted artifacts.
- No Git mutations, dependency changes, PostgreSQL writes, training, deployment or Stage 2.
- Raw ZIPs remain together in `data/raw/`; no unnecessary extraction or whole-history copies.

## Proposed Batch 1 limits

| Resource | New proposed ceiling |
| --- | --- |
| Source months | 2024-11, 2024-12, 2025-01, 2025-02 only, in that order |
| CSV reservations | 40,000,000 additional; 10,000,000 per month; 67,672,000 cumulative including inherited debt |
| Aggregate runtime | 20 hours / 72,000 seconds, including implementation, tests, acquisition, verification, recovery, cleanup and handoff |
| Batch closeout reserve | 2 hours / 7,200 seconds inside the aggregate; unavailable for starting another month |
| Monthly runtime | Initial 4-hour slice; extend automatically with measured progress to at most 6 hours, within the aggregate and reserve |
| Download reservations | 8 GiB aggregate; 2 GiB per month, including metadata, failed attempts and resumed payload reservations |
| Batch-owned new disk, all locations | 24 GiB, including raw/partial ZIPs, outputs, failures, code, tests, reports, scratch and recovery files |
| Active-month owned disk | 10 GiB within the batch allowance; no prefetched month |
| Total retained Stage 1 disk | 48 GiB |
| Cumulative additional Stage 1 disk | 46 GiB against the unchanged original 3,123,535,560-byte baseline |
| Identity / rollback reservation / spill | 2 GiB / 4 GiB / 1 GiB inside the active-month and batch allowances |
| Aggregate processing RSS | 2 GiB, including child processes |
| Free disk reserve | At least 10 GiB on every affected volume |
| Available system RAM | At least 1 GiB before launch; stop below 512 MiB during execution |
| ZIP member / total uncompressed / ratio | At most 1 GiB per member / 2 GiB per archive / 100:1 per member |
| Official metadata | At most 6 requests per month, 20 seconds each, 1 MiB aggregate response body per month |
| Archive HTTP attempts | At most 3 per month, including authenticated resumes |
| Initial parse / identity build | One of each per month; authenticated checkpoint recovery is permitted, blind replacement is not |

These are conservative proposed ceilings, not measured needs or guaranteed fits.
October's authentic worker took approximately 89.55 minutes; four comparable
months would take roughly six worker hours before queue implementation, extra
testing, recovery and different source populations. This is a reference scenario,
not a promised completion time. No fresh remote size or population claim is made.
Before each source and phase, verify actual metadata and remaining capacity. Stop
if the approved limits cannot support it; do not skip a month or increase limits.

The 20-hour clock begins before implementation/tests. Charge all elapsed time,
including recovery and pauses, against the same durable origin. Monthly clocks
begin before source-specific cache/metadata work and include finalization/cleanup.
Shared driver work is aggregate-only; month-specific work is charged to both
scopes without adding overlapping seconds twice to the aggregate. Clock ambiguity
fails closed. The two-hour reserve is for final batch review and handoff, not a
hidden monthly retry pool. Monthly slices are ceilings, not four prepaid grants.

Measure batch ownership at activation separately from the original Stage 1
baseline. Raw files outside Stage 1 count against batch-owned disk. Stage 1
additional bytes are `max(0, retained Stage 1 bytes - 3,123,535,560)`.
Do not add overlapping disk scopes or count reserved phase space again as actual
files. All limits bind together; cleanup never refunds lifetime resource charges.

## Review focus

- A retained archive or completed proof must be authenticated, not blindly reused.
- Late cross-month conflicts must exclude every affected variant while old pins remain reproducible.
- Recovery must not reset clocks/counters or treat a live worker as stopped.
- Scope/search directory descriptors must not hide actual cleanup dependencies.
- A correctly accepted source snapshot must not become a production-label or full-stage PASS claim.

## Execution prompt — use only after explicit approval

```text
APPROVED: Execute Stage 1 Batch 1 under the exact proposed limits and safeguards
in docs/superpowers/plans/2026-10-25-stage1-batch1-kickoff.md.
This authorizes November 2024, December 2024, January 2025 and February 2025 only,
including scoped implementation, acquisition, verification and prospectively
registered exact-file scratch cleanup. It does not approve the other 16 months.

Use goal mode. Resume one matching unfinished Batch 1 goal if present; otherwise
create one. Do not resume the completed October goal or reuse its closed grant.
Complete only when all four months and final validation/cleanup handoff pass.
At a genuine boundary, preserve evidence and report the exact remaining decision;
do not mark incomplete work complete or leave an unexplained failed worker running.

1. VERIFY AND PRESERVE

Verify actual branch, HEAD, Git status/index, worker identity, writer locks,
HANDOFF, PROJECT_STATUS and durable accounting. Preserve all existing local work.
Read AGENTS.md, canonical F/C2/P2, relevant approved ADRs including ADR-0010,
the remaining20 proposal and October report/correction/receipts. Explicit approved
contracts govern requirements; observed evidence governs completion claims.
Stop only for a material unresolved authority/integrity conflict, not a harmless
historical document difference. Preserve historical reports rather than rewriting
them to match current status.

Authenticate the October parent manifest:
data/v2/stage1/october_202410_1/accepted/manifest.json
SHA-256: 2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d.
Verify its accepted/accounting gate and immutable parent chain. Confirm inherited
27,672,000 reservations without refunds or reset. Record a new versioned batch
authorization and separate monthly ledgers linked to the closed history.

Record pre-change non-secret file fingerprints, ownership, resource baselines,
all-path disk scope and code lineage before changing or creating operational files.
Do not print secret configuration values. Do not reorganize accepted paths.

2. MINIMAL QUEUE WIRING AND TESTS

Reuse src/v2/data/acquire.py, fresh.py, collections.py, the October guard/publication
logic and existing exact-file cleanup helpers. Add one small month-parameterized
driver and focused tests; do not copy the October driver four times, invent an
orchestrator or refactor unrelated modules. Select the exact new paths after
checking whether an equivalent driver already exists.

Write failing focused tests before task-related behavior changes. Prove:
- independent monthly and shared budgets, inherited debt and unchanged clock origins;
- resource refusal before an expensive phase, including finalization headroom;
- pinned parent generations, exact duplicates, late conflicts and out-of-order
  calendar admission without changing stable occurrence identities;
- valid cache reuse, dependency-specific invalidation and no hidden source reparse;
- abrupt interruption at proof/publication boundaries and authenticated recovery;
- complete source versus NULL/zero and independent endpoint quality accounting;
- cleanup dependency/path/hash/identity checks, junction/hard-link refusal,
  protected accounting and evidence-preserving interruption recovery;
- observed HTTP attempts/payload versus charged reservations and distinct disk scopes.

Run focused tests first and relevant V2/V1 regressions before authentic execution.
Freeze actual runtime code and dependencies before launch. Record scoped fixes
with new lineage; invalidate only proofs actually affected by those fixes.
Do not rerun broad suites every unchanged month or rebuild retired fixtures merely
to read accepted data. Do not weaken any admission check to obtain PASS.

3. PROCESS FOUR MONTHS SEQUENTIALLY

For 2024-11, then 2024-12, then 2025-01, then 2025-02:

- Check all relevant local caches before making source requests. Reuse compatible,
  authenticated original ZIPs; partial samples or V1 derived tables are not sources.
- Inspect bounded official metadata and actual archive admission constraints.
  Identify URLs, member set, schema, compressed/uncompressed sizes and provenance.
  Label provider-published checksum/member evidence NOT_VERIFIED if unavailable;
  never call an observed central directory an independently published member list.
- Reserve worst-case phase space, rows, runtime and download charges durably before
  work. Include authentication, reconciliation, cleanup and publication overhead.
- Acquire only the active month's ZIP into data/raw. No prefetch for Batch 1.
  Use authenticated resumable transfer; distinguish timeout/resume attempts from
  complete archives and actual payload from reservations. Never refund failures.
- Validate safe ZIP paths, duplicate names, member set, encoding/schema, hashes,
  CRCs and every admitted member to EOF. Do not extract arbitrary paths.
- Parse once to one immutable monthly all-occurrence object. Preserve raw values,
  logical ordinals, member/archive hashes, endpoints and cross-month timestamps.
  Persist authenticated EOF/output/ordering descriptors before expensive identity
  and verification phases. Never silently rebuild an uncheckpointed output.
- Preserve NY_WALL_PROVISIONAL_V1 / OWNER_APPROVED_PROVISIONAL, raw timestamps,
  ambiguous/nonexistent-time quarantine and candidate-hour uncertainty. Provider
  timezone remains unverified. Keep correct 23/25-hour physical-day handling.
- Preserve KNOWN_ID_RECORDED_ENDPOINTS_V1: directions assessed independently,
  unknown endpoints retained in directional provenance-linked quality ledgers.
  Nonempty IDs are not historical-validity proof. Incomplete production counts
  remain NULL/ineligible; no inferred IDs, synthetic flows or fabricated zeros.
- Reconcile cross-month duplicates/conflicts against pinned accepted objects,
  never accepted source CSVs. Exact duplicates retain stable representatives and
  occurrence provenance. Conflicts exclude all variants, including older ones,
  through a new immutable pinned decision generation. Preserve old-generation reads.
- Independently verify identity and exact row/outcome/endpoint/provenance decisions,
  including affected parents. Matching totals alone are not exact verification.
- Authenticate outputs and demonstrate a genuine zero-source-reparse cache hit.
  Publish atomically only after all gates pass; a candidate manifest file alone
  is not acceptance. Preserve crash recovery and fail-closed reader gates.
- Close writers, run the cleanup sequence below and record monthly handoff.
  Continue automatically to the next listed month within the grant; no routine
  owner confirmation is needed. Re-estimate later costs using November measurements
  without changing limits or claiming 24-month performance has been demonstrated.

4. SAFE CLEANUP AFTER EACH ACCEPTED MONTH

Before creating disposable files, register exact owned namespaces/artifact kinds
and cleanup dependencies. Registration is not permission to delete required data.
Keep cleanup plans separate from execution receipts and version them when revised.

After acceptance and closed writers, build a dry-run exact-file deletion plan.
Retain original ZIPs, immutable objects/identities, accepted manifests, provenance,
quality/reconciliation proofs, reusable caches, frozen code, recovery checkpoints
and every authorization/resource/failure ledger. Do not delete old April–June or
October artifacts, failed identities/backups, unregistered files or the protected
June spills under this grant.

Delete only prospectively registered spill/scratch and reproducible test bulk
proven unnecessary to every accepted reader and recovery path. Resolve actual
file/required-directory dependencies; do not confuse search roots with inputs or
ignore a real dependency merely because its field is named root/work/namespaces.
Use existing Windows exact-handle deletion with validated resolved paths, no
junction traversal, authenticated file identity/hash, hard-link checks and
exclusive access. Journal durable intent before deletion and outcome afterward.
No recursive directory deletion, broad globs as deletion targets or deletion of
uncertain files. Preserve unknown files and report why they remain. Integrity,
active-writer or unresolved deletion-state failures stop unsafe cleanup.

After cleanup, reconcile the journal, reauthenticate required accepted files,
exercise manifest-bound readers and genuine parsed/public cache reuse with zero
new source rows. Use representative reader probes plus unchanged authenticated
proofs; do not claim these are new full-history row scans. Report exact files/bytes
removed, bytes retained and any uncertainty. If no safe candidate exists, record
a valid zero-deletion result; never force deletion to claim completion.

5. FINAL BATCH VALIDATION AND HANDOFF

Use the reserved closeout time for final four-month acceptance/accounting review,
post-cleanup reader/cache checks, changed-code regressions if necessary and handoff.
Run no extra source scans unless required evidence is invalid and the original
authorization still permits the work. Explain any necessary repeated verification.

Update the existing 24-month inventory without duplicates and preserve every
source month, including accepted months outside this chronological batch.
If all four pass, the inventory should show eight accepted and sixteen remaining.
Create a concise Batch 1 report/validation and update stage1_verdict.json,
PROJECT_STATUS, HANDOFF and VERIFICATION_LOG with exact references and outcomes.

Report:
- Per-month source URLs, cache/acquisition status, hashes, members and EOF proof.
- Exact rows, reservations, duplicate/conflict and endpoint reconciliation.
- Pinned manifests/parents and independent verification/cache results.
- Per-phase/month/batch time, failed/repeated work, sampled RSS and disk scopes.
- Cleanup dry-run/execution/journal checks, deleted and protected retained bytes.
- Actual commands/test results, changed files, preservation and final Git status.
- Honest PASS/BLOCKED/FAIL per month and for the batch; no unconditional success.
- A measured proposal for Batch 2, March–June 2025, without executing it.

Batch success means BATCH_1_PASS_SOURCE_SNAPSHOT_ONLY, not full Stage 1 PASS.
Historical station validity, contributing-calendar completeness and production
target eligibility remain unverified unless independently demonstrated under
their approved contracts. Preserve Stage 0 CONDITIONAL_PASS and Stage 2 NOT_STARTED.

Stop after the four-month batch handoff, or at a genuine integrity, physical,
runtime, recovery or contract boundary. No other months, Stage 2, training,
PostgreSQL, dependency changes, deployment, Git mutations or raw-data publication.
```

## Planning completion checklist

- [x] Scope limited to four specified months; existing accepted months preserved.
- [x] Separate proposed grant, accounting semantics and resource stop conditions included.
- [x] Reuse, focused tests, abrupt recovery, verification and publication requirements included.
- [x] Per-month registered cleanup and final cache/reader validation included.
- [x] Final evidence, eight-of-24 expectation and sixteen-month boundary included.
- [x] Owner approval and implementation/execution — completed subsequently; drafting alone granted no authority.
