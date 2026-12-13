# ADR 0010: Source-once storage and immutable collection generations

## Owner-approved Batch 3 execution addendum — 2026-10-26

The owner approved the exact limits in `artifacts/v2/ingest/batch3_proposal.md`
and subsequently requested archival first and then starting Batch 3. The 19
historical review chats were archived; the main coordinator remains open.
`batch3_authorization_v1.json` is the separate immutable grant for 2025-11/12,
2026-01/02/03 and 2026-07/08/09 only. Admit sequentially with no prefetch or
parallel workers. Skip connection-reuse optimization/benchmark and verifier
materialization redesign. All monthly and aggregate ceilings apply together;
routine progress-supported slices cannot raise the hard limits.

The existing post-acceptance exact-file scratch exception extends only to newly
owned, prospectively registered disposable files within
`data/v2/stage1/batch3_202511_202609/` and the sibling monthly directories
`batch3_202511/`, `batch3_202512/`, `batch3_202601/`, `batch3_202602/`,
`batch3_202603/`, `batch3_202607/`, `batch3_202608/`, `batch3_202609/`.
Closed writers, dependency/reader checks, path/junction/hardlink/hash checks and
durable exact-file deletion receipts remain mandatory. Preserve original ZIPs,
all older data, accepted objects, required checkpoints, producer code, failures
and cumulative charges. Do not clean April–June, Batch 1/2 or unknown backups.

The new grant requires a minimum 2,700-second monthly closeout reservation,
including refusal when monthly or aggregate authority/final-handoff headroom is
insufficient. Preserve larger measured requirements and old grant behavior.
This is an execution/retention addendum, not a change to C2–C8, completeness,
production eligibility or Stages 0–8. No Stage 2, Git mutations, dependencies,
PostgreSQL, training or release is authorized. Earlier dated grants remain closed.

## Owner-approved Batch 2 execution addendum — 2026-10-25

The active owner implementation goal authorizes the March–October 2025 queue
under `artifacts/v2/ingest/batch2_authorization_v1.json` and the eight-month
kickoff plan. Process one month at a time, without prefetch, and continue after
the internal June checkpoint only while the same grant remains valid. The final
eight source months require a separate grant; no Stage 2 work is authorized.

The existing exact-file scratch exception extends only to prospectively
registered disposable files inside `data/v2/stage1/batch2_202503_202510/` and its
eight sibling monthly directories `batch2_202503/` through `batch2_202510/`.
Acceptance, closed writers, authenticated dependency/cache checks and exact-file
safety/journaling remain mandatory. Preserve all old artifacts and required
monthly objects, raw ZIPs, recovery/code evidence and failed resource accounting.
All independent grant ceilings apply simultaneously; cleanup refunds nothing.
This addendum changes execution scope only, not scientific definitions or gates.

## Owner-approved Batch 1 execution addendum — 2026-10-25

The active owner request approves
`docs/superpowers/plans/2026-10-25-stage1-batch1-kickoff.md` under the exact new
grant in `artifacts/v2/ingest/batch1_authorization_v1.json`: November 2024 through
February 2025 only, sequentially. The other sixteen missing months are not
authorized. Closed grants, accepted data and scientific contracts remain intact.

The October exact-file cleanup exception is extended solely to prospectively
registered, newly owned disposable scratch/test bulk inside
`data/v2/stage1/batch1_202411_202502/`, `batch1_202411/`, `batch1_202412/`,
`batch1_202501/` and `batch1_202502/`. The last four are sibling directories
directly under `data/v2/stage1/`, not children of the first directory.
Acceptance, closed collection writers, authenticated dependency/cache checks,
safe exact-file deletion and durable intent/outcome reconciliation remain required.
Unknown files remain protected; a zero-deletion result is valid. This grants no
cleanup of older workspaces, original archives, accepted artifacts, required
recovery/provenance/code or any authorization/failure/resource accounting.

Status: Accepted for implementation and synthetic validation by the owner's
2026-10-22 request. Real-data execution, migration, cleanup, acquisition and budget
changes require separate authority. This decision changes Stage 1 storage only;
Stages 0–8 and all scientific admission gates remain unchanged.

## Decision and terms

A **monthly object** is authenticated, target-independent canonical Parquet
containing every source occurrence, not merely currently accepted rides. Existing
authenticated caches may be referenced without copying. A **generation** is an
immutable collection manifest with one source month added in admission order and
an immutable SQLite identity delta. A **delta** contains new or changed ride-ID
decisions only; its pinned parent chain supplies unchanged decisions. There is no
mutable latest identity index and no repeated full-history Parquet materialization.

Source admission requires a pinned complete source proof, member EOF/CRC/hash and
row receipts, canonical input hashes, policy versions and transformation identity.
Current implementation also revalidates canonical fields against preserved raw
JSON without CSV decoding. The new source-proof envelope is not a claim that an
old incomplete proof has acquired missing evidence. Adapting authentic legacy
proofs requires a separately authorized, explicit provenance bridge.

Occurrence identity remains archive/member/logical-record provenance. Existing
`record_index` values remain stable and append-only, including out-of-order month
backfills. Exact duplicates retain `FIRST_ADMITTED_RECORD_INDEX_V1`; event time or
calendar-month ordering does not replace admission order. All conflicting variants
are excluded in the applicable generation while their complete source occurrences
remain retained. Missing ride IDs never collapse unrelated records.

Every new-format reader requires an explicit manifest hash and matching COMPLETE
acceptance receipt, authenticates the entire pinned parent chain, and applies its
decisions consistently to canonical, quarantine, occurrence and directional-quality
views. No filesystem glob or latest pointer is an admission interface. Raw endpoint
quality retains all source occurrences, including duplicates and quarantines; it
is streamed from the same canonical fields instead of stored in another permanent
copy. Existing physical snapshots remain readable through the same reader entry
point using their original verifier and receipt; they are not rewritten or
implicitly converted into a new-format parent.

## Recovery, caches and resource controls

Each generation owns its SQLite output, uses bounded batches and an explicit
maximum page allocation, and publishes no shared mutable identity state. A failed
or unpublished generation cannot alter its parent. Descriptors are durably pinned
before expensive verification. Completed, authenticated phases can be reused;
unanchored identity files fail closed instead of being deleted or rebuilt silently.
The accepted manifest is usable only after cache authentication and a matching
COMPLETE receipt. A stale writer lock requires explicit recovery handling.

Parsed-cache identity includes source bytes, schema/parser/timezone/quality policy
and transformation identity. Verifier-only changes and downstream target/mapping
versions do not invalidate unaffected monthly objects. Collection membership,
identity generations and later target/mapping versions invalidate their dependent
logical or downstream artifacts. Legacy snapshot identities remain frozen.

Exact provenance uniqueness checks use bounded ordinal ranges rather than global
wide DISTINCT operations. Before expensive phases, reserve output, rollback journal,
spill and buffer headroom against existing disk/free-space caps. DuckDB's configured
1-GiB spill maximum and SQLite's declared page limit bound those allocators; the
sampled watchdog remains secondary protection, not a strict byte/RSS guarantee.
Allocator refusal is a failed/unaccepted generation, never permission to raise a cap.

## Preservation and consequences

Retain accepted objects, source proofs, frozen code, quality evidence and every
failure/resource receipt. Cleanup is a non-mutating exact-file proposal only;
dependency checks include private checkpoints and frozen parser backups. No deletion
is authorized by a dry run, and no deletion refunds cumulative counters. Existing
preservation requirements remain until explicitly amended.

The delta chain is bounded to the approved 24 source months. It trades repeated
wide copies for bounded parent lookups and authenticated monthly objects. Real
throughput, disk peaks, source-proof migration and the proposed 80-GiB/2–4-hour
envelopes remain unverified until an authorized pilot. No new dependency, service,
CI workflow, public-data release or paid infrastructure is introduced.

`NY_WALL_PROVISIONAL_V1`, `KNOWN_ID_RECORDED_ENDPOINTS_V1`, unknown/NULL versus
complete-source zero, forecasting leakage, historical identity and separate
conservation-safe replay safeguards are unchanged. June remains BLOCKED_DISK;
its proposed 10-GiB cap is not approved by this ADR.

## Execution clarification — 2026-10-23

The preceding June BLOCKED sentence records the earlier decision's execution
state, not the current checkpoint. June's separately authorized legacy source-
snapshot verification subsequently passed; original failure records remain.

The owner approved an April-only source-once pilot and then one additional initial
build to correct the physical-order assumption. That pilot passed; see
`artifacts/v2/ingest/april_ordering_closure.json`. Stable logical ordinals do not
require physically sorted Parquet. Exact ordinal coverage and bounded allocation
are validated before identity construction, and a source-hash-bound descriptor
governs all dependent logical readers. Parsed objects and scientific targets are
unchanged; this implements the original stable-identity decision, not a new gate.

Both failed and new pilot namespaces share the original resource grant. Old failed
outputs and executed code remain preserved. May/June integration, cleanup and the
remaining 21-month acquisition require separate authority; no later stage begins
from this clarification.

## Owner-approved October-only execution and retention addendum — 2026-10-24

`artifacts/v2/ingest/october_authorization_v1.json` records the separately
approved October 2024 fresh-source pilot and its unchanged physical, lifetime
accounting and runtime limits. It does not authorize the remaining months.
Original ZIPs remain together in `data/raw/`; the pilot guard includes its owned
ZIP and partial file outside Stage 1. Accepted April–June paths and bytes remain
unchanged. Fresh admission appends logical occurrence indices even when its
calendar month precedes its pinned June parent.

The earlier preservation and dry-run clauses continue to govern all legacy
files. The sole new exception permits removal of newly registered, October-owned
disposable scratch/test bulk files under the exact boundary
`data/v2/stage1/october_202410_1/`, after atomic acceptance, authenticated cache
and recovery checks, closed writers, exact-file dependency/path/identity/hash
checks and durable deletion intent/outcome receipts. A narrowly registered
scratch namespace must declare allowed artifact kinds before their creation.
Registration alone does not establish deletion eligibility. Raw archives,
accepted objects, identity generations, required checkpoints, frozen code and
all provenance/failure/resource evidence remain protected. Uncertain deletion
outcomes fail closed. Cleanup never refunds any lifetime counter.
