# Citi Bike V2 — Remaining Sixteen Months Implementation Plan

## Execution disposition — 2026-10-26

The first eight-month batch (March–October 2025) is complete:
**BATCH_2_PASS_SOURCE_SNAPSHOT_ONLY**. Tasks 1–5 below have executed with final
evidence in `artifacts/v2/ingest/batch2_validation.json` and its execution report.
Original checklist wording is retained as the approved plan, not an outstanding
instruction to rerun completed work. August's replacement build and runtime
extensions are separate preserved owner authorizations, not a silent change to
the original single-build gate. Failed debt and all physical ceilings remain.

The second eight-month batch is **not executed or authorized** by this
disposition. Its updated measured-cost proposal is
`artifacts/v2/ingest/batch3_proposal.md`. Stage 1 remains IN_PROGRESS and Stage 2
has not started. The roadmap remains Stages 0–8.

> **For agentic workers:** Use superpowers:executing-plans for inline execution after explicit approval. Use goal mode, resume a matching existing goal, and do not create duplicate goals. Complete the checklist in order. This document is a proposal, not an active resource grant.

**Goal:** Accept the remaining sixteen source months in two separately authorized eight-month batches, with sequential monthly verification, safe cleanup and complete handoffs.

**Architecture:** Reuse the existing source-once queue, immutable monthly objects and manifest-pinned identity/conflict generations. Eight months form an authorization boundary, not eight simultaneous workers or one indivisible job. Every accepted month remains independently recoverable.

**Tech stack:** Existing Python environments, Parquet, SQLite, installed verification tools and Windows exact-file cleanup helpers. No new dependencies or orchestration framework.

**Spec:** Canonical master plan Stage 1 F/C2/P2, approved ADRs 0005–0010, current Phase 2 amendments, Batch 1 validation/inventory and the earlier March–June proposal.

## Status and verified planning checkpoint

Prepared on 2026-10-25. **PLANNED — NOT STARTED.** Approval of this document for writing does not authorize downloads, source processing, deletion or changes to resource limits.

Subsequent execution status: the active owner goal, `start implementation as
plnned`, authorizes the first eight-month batch. Its immutable limits are recorded
in `artifacts/v2/ingest/batch2_authorization_v1.json`, starting at the original
goal epoch 1792929142. Implementation and preflight tests have started; source
acquisition remains gated on successful preflight. The initial planning status
and proposed table below are retained rather than backdated. Batch 3 remains
proposal-only.

The repository branch and HEAD were checked during preparation:

- Repository: `C:\Users\BIT\Documents\Repo\bike-share-project\bike-share-demand-forecasting`.
- Branch: `stage/0-admission`.
- HEAD: `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`.
- Current records report eight accepted months, sixteen remaining, and 37,861,000 cumulative reserved source rows. These records were inspected, not fully reverified.
- February parent manifest SHA-256 was freshly checked: `284a8ab3ece9df0912d35c4c6a263e151cd6228d27367c0ab6b0fc28af22040f`.
- Parent path: `data/v2/stage1/batch1_202502/accepted/manifest.json`.
- No `python.exe` process was observed during inspection. This is a point-in-time observation, not launch authorization or a complete writer-lock audit.

The eight-month scope below replaces the earlier four-month March–June proposal **for future planning only**. Preserve historical grants and receipts unchanged. This is an execution-batch addendum, not a replacement for the canonical Stages 0–8 roadmap.

## Batch boundaries

| Batch | Exact months, in processing order | Completion checkpoint |
| --- | --- | --- |
| Batch 2 | 2025-03, 2025-04, 2025-05, 2025-06, 2025-07, 2025-08, 2025-09, 2025-10 | 16 of 24 source months accepted |
| Batch 3 | 2025-11, 2025-12, 2026-01, 2026-02, 2026-03, 2026-07, 2026-08, 2026-09 | 24 of 24 source months accepted |

Run one active month, with no prefetch. Record an internal checkpoint after June 2025 and continue July automatically within the approved Batch 2 grant. Batch 3 requires its own resource proposal and approval after measured Batch 2 results. Do not borrow Batch 3 resources or execute it under Batch 2 authority.

## Global constraints

- Preserve V1, all dirty/untracked work, accepted April–June 2026/October 2024/Batch 1 artifacts, original executed-code capsules and failed accounting.
- Remain on the current branch. No staging, commits, checkout, pushes, merges or new worktree.
- No dependency changes, PostgreSQL writes, training, frontend work, deployment or Stage 2.
- Keep original raw ZIPs together in `data/raw/`; reuse authenticated compatible caches. Never redownload an identical valid archive unnecessarily.
- No old CSV reparsing or whole-history output copies. Reuse target-independent canonical objects and valid proofs.
- Preserve `NY_WALL_PROVISIONAL_V1` / `OWNER_APPROVED_PROVISIONAL`, raw timestamps, candidate UTC hours and DST quarantine; never claim provider confirmation.
- Preserve independent endpoints under `KNOWN_ID_RECORDED_ENDPOINTS_V1`. Nonempty station IDs do not establish historical validity.
- Incomplete source and unresolved production eligibility remain NULL/ineligible. Do not turn unknown demand into zero or simulator external flows.
- Exact duplicates retain stable representatives and occurrence provenance. Conflicting IDs exclude every affected variant, including earlier months, through pinned decisions; old generations remain reproducible.
- Provider checksum, remote-byte identity and independently published member-list evidence remain NOT_VERIFIED where unavailable. Stop if the applicable gate requires unavailable evidence; do not weaken it.
- A successful batch is SOURCE_SNAPSHOT_ONLY. Stage 0 remains CONDITIONAL_PASS; Stage 1 remains IN_PROGRESS until its full gate is satisfied.

## Proposed Batch 2 grant — approval required before execution

GiB means 1,073,741,824 bytes. These are ceilings, not measured consumption or guarantees of completion.

| Resource | Proposed limit |
| --- | --- |
| Additional source-row reservations | 80,000,000 aggregate; 10,000,000 per month |
| Inherited / cumulative ceiling | 37,861,000 / 117,861,000; verify inherited debt first |
| Aggregate wall-clock runtime | 129,600 seconds / 36 hours, starting with implementation authorization |
| Final closeout reserve | 14,400 seconds / 4 hours inside aggregate, unavailable for starting new source work |
| Monthly runtime | Initial 14,400 seconds; progress-based extensions to 21,600 seconds maximum |
| Download payload reservations | 16 GiB aggregate; 2 GiB per month, including failed/resumed traffic and metadata payload |
| Archive HTTP attempts | At most 3 per month |
| Metadata requests | At most 6 per month; 20-second timeout; 1 MiB response body per month |
| New batch-owned disk, all locations | 32 GiB, including raw ZIPs, scratch, failed artifacts, tests and public companions |
| Active-month disk | 10 GiB inside aggregate |
| Retained Stage 1 / additional Stage 1 | 48 GiB / 46 GiB against unchanged 3,123,535,560-byte baseline |
| Identity / rollback reservation / DuckDB spill | 2 GiB / 4 GiB / 1 GiB inside applicable disk caps |
| Aggregate processing RSS | 2 GiB, including children |
| Free-disk reserve | At least 10 GiB on every affected volume |
| Available system RAM | At least 1 GiB before launch; stop below 512 MiB during execution |
| ZIP admission | Member at most 1 GiB; aggregate uncompressed at most 2 GiB; ratio at most 100:1 |
| Initial parse / identity build | One each per month; thereafter authenticated checkpoint recovery only |

Charge implementation, synthetic tests, acquisition, hashing, parsing, verification, publication, pauses, failures, cleanup and handoff. Do not reset counters, refund failures or backdate grants. Unspent old grants confer no new authority. Reserve worst-case phase space before expensive work and refuse a phase if its estimate plus closeout cannot fit. Eight monthly maxima do not override the aggregate ceiling.

### Measured basis, estimates and storage feasibility

Batch 1's proposal records approximately 26–28 minutes for identity plus independent verification of 2.1–2.3 million rows, and approximately 6 minutes parsing. These winter-month measurements do not prove summer throughput. Standby inflated historical wall time and must not be treated as active processing throughput.

Existing inventory sizes for March–October total **7,049,660,460 bytes**, approximately **6.57 GiB** of raw ZIPs. These are historical metadata, not fresh availability or download guarantees. A planning estimate is roughly **8–16 active worker hours** for eight ordinary months, potentially longer for larger files, verification-chain growth or recovery. The proposed 36-hour ceiling provides headroom, not a promise.

Recompute current retained bytes and projected peak before launch and each month. Count retained monthly objects, current-month output, rollback reservation, spill, retained failures and raw files separately; do not double-count overlapping scopes. The 32-GiB batch cap does not mean 32 GiB can be added to current Stage 1 storage under its independent 48-GiB cap. If the next month cannot fit, stop before acquisition and propose the exact smallest amendment. Do not assume cleanup savings.

## Review focus

1. Batch 2 accidentally reading/writing Batch 1 hardcoded paths or its closed grant.
2. Parent accounting shape differing from the October-specific inherited-debt check.
3. Recovery reopening accepted months or resetting closure timestamps and failed debt.
4. Late cross-month conflicts or changed code incorrectly reusing an affected proof.
5. Cleanup or a stale lock harming retained artifacts, or disk scopes omitting external raw files.

## Implementation tasks

### Task 1 — Preflight and versioned authorization

**Files:** Create `artifacts/v2/ingest/batch2_authorization_v1.json` and private accounting under `data/v2/stage1/batch2_202503_202510/` only after execution approval.

- [ ] Recheck Git state, current handoff/status, locks and process identities; preserve all work.
- [ ] Authenticate the final Batch 1 parent, per-month receipts, debt and original frozen producer lineage. Record pre-change fingerprints and scoped backups where needed.
- [ ] Audit all 24 unique inventory months and local caches without reparsing accepted CSVs.
- [ ] Record fresh RAM/disk census and admission estimates. Persist immutable authorization and ownership registrations before creating disposable scratch or tests.
- [ ] Start runtime accounting when execution is authorized, not when parsing starts. Resume only a matching active goal; otherwise create one explicitly scoped to Batch 2 plus final handoff.

### Task 2 — Minimal reusable queue wiring and regression proof

**Files:** Modify `scripts/stage1_batch1.py` and `scripts/stage1_batch1_closeout.py`; extend relevant `tests/v2/test_batch1*.py`. Reuse `src/v2/data/` acquisition, fresh-source, collections and publication helpers.

**Interface:** Add an explicit `--authorization` path while preserving legacy defaults. Configure `work_relative_path`, `month_directory_prefix`, `artifact_prefix` and explicit `owned_companions` through the grant. Use sibling monthly directories `data/v2/stage1/batch2_202503/` through `batch2_202510/`; do not nest them under the shared work directory.

- [ ] Write failing tests for Batch 2 path isolation, legacy defaults, closed-grant refusal and complete all-location ownership accounting.
- [ ] Replace only hardcoded Batch 1 routing and four-month reporting assumptions needed for this queue. Do not duplicate the pipeline.
- [ ] Validate inherited debt against authenticated predecessor aggregate accounting; do not assume the February monthly budget has October's accounting fields.
- [ ] Prove immutable closed-month receipts survive recovery. Skip repeated completed monthly closeout; authenticate the necessary parent chain for pending admissions.
- [ ] Preserve old producer capsules. Pin revised driver code separately; do not reject an old accepted parser proof merely because the current queue driver changed.
- [ ] Test late conflicts, exact duplicates, out-of-order source admission, pinned generations, cache invalidation, interruption/recovery, resource refusal and report tampering using synthetic fixtures.
- [ ] Run focused tests, then the full V2 and separate original V1/Stage 0 suites before acquisition. Record actual results, not historical totals.

Commands, after registering a fresh test directory under the Batch 2 ownership ledger:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/tests/preflight-v2
.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/tests/preflight-v1
git diff --check
```

Run tests under the existing resource guard. Never reuse a populated pytest basetemp that could delete earlier evidence.

### Task 3 — Sequential monthly execution

- [ ] For each authorized month: audit local cache, obtain bounded official metadata, reserve resources, acquire only if needed, and verify the expected members/headers/schema/sizes/CRC/hashes to EOF.
- [ ] Parse once to immutable all-occurrence canonical Parquet; persist provenance, source proof, validated logical ordering and output descriptors before expensive verification.
- [ ] Build one identity generation; independently verify exact identities, duplicate/conflict decisions, endpoint ledgers and every required projection. Matching totals alone are insufficient.
- [ ] Authenticate outputs, demonstrate genuine zero-source-reparse caches and atomically publish the pinned accepted manifest. Readers must ignore incomplete generations.
- [ ] Record measured phase costs, rows, resources, failures and remaining budgets. Fix scoped defects with focused tests; invalidate only affected proofs.
- [ ] After June, write the internal four-month checkpoint and continue July without routine confirmation, provided all gates and limits hold.
- [ ] If output becomes quiet, inspect the recorded PID/creation time/checkpoint before recovery. Never launch a duplicate writer on an observation timeout.

### Task 4 — Exact owned cleanup after acceptance

**Reuse:** `scripts/stage1_cleanup.py` and existing monthly cleanup helpers; no broad recursive deletion.

- [ ] Register new disposable namespaces prospectively. Derive exact candidates only after monthly acceptance and closed writers.
- [ ] Check accepted-manifest, downstream-reader, checkpoint and recovery dependencies. Preserve raw ZIPs, canonical objects, identities, quality/provenance, source proofs, manifests, executed code and all failure/resource accounting.
- [ ] Use existing Windows resolved-path, junction, hardlink, exclusive-handle, hash and intent/outcome safeguards. Unknown ownership means retain, not delete.
- [ ] Delete only explicitly approved Batch 2 disposable exact files. Do not delete old April–June, October, Batch 1, backups or protected spills under this grant.
- [ ] Authenticate required artifacts and zero-row cache/reader checks after cleanup. Record actual savings; zero eligible files is valid. Do not refund resource charges.
- [ ] Repeat eligible shared-test/scratch checks after final regression, without deleting new or unregistered files.

### Task 5 — Final verification and handoff

**Files:** Create `artifacts/v2/ingest/batch2_execution_report.md`, `batch2_validation.json`, `batch2_inventory.json` and the next-batch proposal. Update the current Stage 1 verdict, `docs/PROJECT_STATUS.md`, `docs/HANDOFF.md` and `docs/VERIFICATION_LOG.md` without rewriting history.

- [ ] Confirm all eight months have authenticated acceptance, exact reconciliation, cache and cleanup receipts, with no unresolved publication gate.
- [ ] Run final relevant regressions and independent review of changed code; do not repeat unchanged broad suites every month.
- [ ] Reconcile exactly 24 unique months, 16 accepted and 8 remaining. Preserve SOURCE_SNAPSHOT_ONLY limitations and unresolved historical identity/calendar completeness.
- [ ] Report commands/results, per-phase timings, retained and peak disk, RSS limitations, cleanup savings, failed debt, code lineage, Git status and remaining blockers.
- [ ] Propose Batch 3 row/runtime/disk/download budgets from observed Batch 2 costs and remaining metadata. Do not execute Batch 3.
- [ ] Mark the goal complete only after all eight months and final handoff genuinely pass. At an exhausted grant or unresolved integrity/evidence boundary, preserve checkpoints and report the exact blocker; never fabricate PASS.

## Ready-to-use goal-mode kickoff prompt

```text
Use goal mode to implement and execute Batch 2 under
docs/superpowers/plans/2026-10-25-stage1-batch2-eight-month-kickoff.md.

Approve only March–October 2025, sequentially, with automatic continuation
after each accepted month and the internal June checkpoint. Approve the
exact proposed Batch 2 limits in that plan, including 80,000,000 new row
reservations, 117,861,000 cumulative ceiling, 129,600 total seconds with
14,400 seconds reserved inside that total for closeout, and all unchanged
monthly, RAM, disk, free-space, transfer and integrity safeguards.

Resume a matching goal; otherwise create one for Batch 2 acceptance and
handoff. First verify actual Git/worker/checkpoint/accounting state and
authenticate the February parent. Persist a versioned grant before work.
Preserve V1, accepted artifacts, failed debt and original code lineage.

Implement only the minimal queue configuration and required regression
tests. Reuse existing source-once helpers, raw caches and valid checkpoints.
Never reparse accepted source CSVs or copy the whole historical collection.

Authorize acquisition only for the active month and post-acceptance cleanup
only of prospectively registered, dependency-checked, disposable exact
Batch 2 files. Preserve required data/evidence and all older artifacts.
Run scoped fixes and authenticated recovery automatically within the grant;
do not ask for routine monthly confirmation or silently extend limits.

Require independent exact reconciliation, pinned conflict generations,
authenticated output, zero-reparse caches and atomic monthly acceptance.
Record measured costs and final validation. Complete the goal only after
all eight months, safe cleanup and honest final handoff; otherwise report
the precise integrity/resource/authority boundary with durable checkpoints.

Prepare, but do not execute, the final eight-month Batch 3 proposal.
No dependencies, Git mutations, PostgreSQL, training, deployment or Stage 2.
Stop after Batch 2 handoff. A batch PASS remains SOURCE_SNAPSHOT_ONLY.
```

This prompt is provided for subsequent explicit execution approval. No temporary power-setting or awake API change is authorized by this plan; prevent unintended standby operationally or obtain a separate narrowly scoped awake-request approval. Pauses remain charged.
