# Remaining-month Stage 1 execution plan

Historical proposal: October subsequently passed its separate fresh-source
pilot. The active inventory is `october_queue_inventory.json`; the current
next-batch proposal is `remaining20_execution_plan.md`. Preserve the notes and
closed prompts below as history; do not execute them or count October twice.

## Current proposal — 2026-10-24

This is a Stage 1 execution proposal, not a replacement roadmap or authority to
download/process another month. Stages 0–8 and all scientific gates are unchanged.
The older execution notes and authorization prompt below retain historical context;
do not execute the closed April pilot or repeat accepted May work from them.

### Verified checkpoint and inventory

May and June source-once integration are accepted (`completion_2026-05_result.json`
and `completion_2026-06_result.json`). Their exact projection, independent
identity, authentication and zero-reparse cache gates passed. See
`may_june_completion_handoff.md` for the terminal accounting and test results.

June's measured identity-generation/independent-verification phase took
2,908.229 seconds; exact legacy equivalence took 4,552.680 seconds; final
authentication took 12.395 seconds and cache verification 23.259 seconds.
Its complete closure charged 7,563.444 seconds, including overhead. Sampled
peak aggregate RSS was 1,506,623,488 bytes, owned integration disk
2,383,296,797 bytes and temporary disk 23,284,821 bytes. These are measured
cached-migration costs, not a fresh-source ingestion benchmark.

`completion_queue_inventory.json` confirms exactly 24 unique target source months
from October 2024 through September 2026. Full local ZIPs exist for April, May and
June 2026; the other 21 are required. This metadata refresh did not rehash those
ZIPs or request remote metadata. Recorded official sizes/hashes must not be
presented as newly provider-verified bytes. Reuse any valid compatible cached ZIP
discovered at the next authorized preflight; never use V1 derived/model tables.

Missing months are 2024-10 through 2024-12; every month of 2025; and 2026-01,
2026-02, 2026-03, 2026-07, 2026-08 and 2026-09. No 25th target month is implied.
Any genuinely required boundary-source investigation needs separate scope.

### Smallest next implementation/pilot scope

The current CLI remains restricted to `april_initial` and calls the legacy
ingestion engine. `source_once_integration.py` migrates authenticated retained
objects; it is not a fresh-archive acquisition/parser interface. Therefore a
small raw-to-source-once adapter is still required before the 21-month queue.
Do not simply run the legacy cumulative-output loop for another 21 months.

Reuse the existing ZIP audit, `stream_archive`, canonicalizer, bounded Parquet
writer, resource/accounting helpers and collection publisher. Member SHA-256
must be admitted before `stream_archive` emits final provenance fields. Reuse
the bounded byte-hash preflight; distinguish byte-only hash scans from the one
CSV-record parse and charge their I/O/runtime honestly. Do not invent final
member hashes or silently alter the canonical schema to avoid this step.

Write one immutable all-occurrence monthly object, then an immutable identity
delta and pinned collection. Benchmark larger bounded row groups for new objects
(64,000 rows is only a candidate, with a separate byte bound). Do not compact or
rewrite the accepted April–June objects just to match the new layout. Preserve
append-only occurrence ordinals even when earlier source months are admitted.

The fresh-month acceptance check is the canonical source/member/row/endpoint and
independent identity gate, not comparison to a nonexistent legacy oracle. The
full-history physical-projection comparison is a one-off migration requirement
for the cached legacy snapshots. Keep old bytes/pinned generations reproducible,
test affected cross-month decisions, and retain the final full-window gate.

Recommended first missing-month pilot: **2024-10**, whose recorded ZIP size is
1,006,602,893 bytes (not remotely refreshed here). Proposed new grant only:

| Resource | Proposed pilot ceiling, not current authority |
| --- | --- |
| Real CSV row reservations | 10,000,000 additional; 32,516,000 cumulative including closed debt |
| Execution | 14,400 seconds including tests, download, hashing, parsing, verification, publication and recovery |
| New downloaded payload | 2 GiB including failed/partial transfers; metadata payload included |
| Pilot-owned new disk | 10 GiB including monthly object, failures, journal, spill and scratch |
| SQLite identity / rollback / DuckDB spill | 2 GiB / 4 GiB / 1 GiB, included in the 10-GiB ceiling |
| Total retained Stage 1 / additional | Keep 36 GiB / 34 GiB against 3,123,535,560-byte original baseline |
| Aggregate processing RSS | 2 GiB including children |
| Free disk / available RAM | 10 GiB free; 1 GiB RAM at launch and 512 MiB during execution |

Retain existing archive/member/decompression, encoding, retry and schema limits.
Admit actual metadata before parsing; stop if those limits cannot support this
archive. Safety caps are not source adequacy claims. No failed charge is refunded.
Record separate new accounting linked to the closed May/June grants; their unused
resources do not become a new source-processing allowance.

### Remaining queue and cleanup decision

Use one active month and at most one queued raw archive. Separate downloaded
payload, retained raw bytes, permanent monthly objects/deltas, active scratch,
failed growth and the free-space reserve. Never copy the historical collection
for each admitted month. Preserve the complete 24-month target and production
identity/calendar gates; all source-snapshot labels remain qualified.

The older 94-hour / 210-million-additional-row / 20-GiB-download / 80-GiB-retained
envelope below is **not activated or proven** by cached migration. Calibrate it
using the fresh pilot, including parsing, parent lookup fan-out, finalization,
authentication, cache checks, publication and recovery. Seek one consolidated
queue approval after calibration, not routine confirmation for every month.
Do not derive row populations from compressed archive sizes.

The six exact June spill candidates still total 347,668,480 logical bytes;
the refreshed dry run classifies them conservatively as dependencies and certifies
zero deletable bytes. No cleanup is authorized. Before future cleanup, complete
the transitive reader/cache/preservation census, including accepted aliases and
executed-code backups. Separately inventory owned synthetic fixture scratch:
many small files add census cost, but their ownership/dependencies must be proven
before approving deletion. See `completion_cleanup_dry_run.json` and the existing
exact-path cleanup proposal. Future batch scratch cleanup needs an explicit
post-acceptance ownership policy and must never refund accounting.

### Proposed next execution prompt — not yet authorized

```text
Implement the smallest fresh-archive-to-source-once adapter using the existing
Stage 1 reader, canonicalizer, durable accounting and pinned publisher. Preserve
V1, all accepted April–June generations, original code and failed accounting.
Do not invoke the legacy whole-history-copy loop or reparse cached months.

Authorize one 2024-10 pilot only after recording a new prospective grant:
10,000,000 additional CSV reservations / 32,516,000 cumulative;
14,400 seconds including implementation tests, acquisition, byte hashing,
parsing, verification, publication and recovery; 2 GiB new downloaded payload;
10 GiB new owned disk including 2 GiB identity, 4 GiB rollback and 1 GiB spill;
36 GiB Stage 1 total / 34 GiB additional against baseline 3,123,535,560 bytes;
2 GiB aggregate RSS, 10 GiB free disk, 1 GiB available RAM before launch and
512 MiB during execution. Unused prior grants are not transferable.

Verify official metadata, all caches, archive/member limits and physical headroom
first. Do not redownload an already verified identical ZIP. Refuse the pilot if
actual metadata cannot fit. Preserve authenticated member hashes and provenance
before emitting canonical records; distinguish byte-only hashing from CSV parsing.
Write one bounded all-occurrence monthly object and immutable identity delta.
Keep append-only occurrence identities despite out-of-order source-month admission.

Test synthetic conflicts/duplicates, unchanged old-generation reads, ordinal
completeness, policy-specific cache invalidation, abrupt recovery and resource
refusal first. Keep exact source/member/row/endpoint reconciliation, independent
identity verification, output authentication, zero-reparse cache checks and atomic
acceptance. Do not compare fresh data to a nonexistent legacy oracle. Preserve
timestamp, endpoint, NULL/zero and replay contracts and all failure charges.

Allow routine scoped fixes/checkpoint recovery within that grant, not automatic
reparsing or retries that exceed reservations. Use one active archive; do not
start a second month. Report authentic phase costs, retained/peak storage and
an evidence-calibrated 21-month queue proposal. Stop after the pilot or a genuine
integrity/resource/authority boundary. No cleanup, dependencies, Git mutation,
PostgreSQL, training, Stage 2 or public raw-data release.
```

Approval is required for that prompt's new implementation/acquisition scope and
numeric grant. It is a proposal, not authorization obtained from May/June success.

## Historical execution note — 2026-10-23

Current boundary: May verification is stopped on its runtime allowance; no new
May source-once acceptance or June execution occurred. The authenticated identity
is retained. See `may_verification_runtime_boundary.md`; the 21-month queue is
not ready or authorized, and no numerical completion budget is yet established.

### Preliminary measured migration constraints

May's completed identity is authenticated; source-once acceptance and June
integration remain pending. The built-identity boundary was authenticated within
10,310.3217714 seconds of the original combined identity/verification phase
start. This is a boundary observation, not an isolated build benchmark or a
completed independent-verification time. All earlier tests and interrupted work
remain charged. Verification-only recovery starts from a 12,563.025813699933-second
May charge, with no transfer of June's allowance.

The authenticated May logical-reader descriptor contains 4,695 physical groups
for 4,694,878 occurrences, with 878–1,000 rows per group. Small-group overhead and
the independently demonstrated overlapping filesystem censuses are scaling
risks. The sampler lock is now tested and deployed; its end-to-end speed benefit
is not yet measured. Do not assign all elapsed time to either cause without a
controlled comparison.

For the proposed new-archive adapter, benchmark a bounded, larger monthly write
batch/row-group size before setting queue budgets. A size such as 64,000 rows is
a candidate, not an approved contract or measured optimum. Preserve occurrence
ordinals, raw values, member EOF/provenance and all duplicate/conflict evidence.
Do not rewrite accepted donor objects or compact historical data under the
current grant. Reuse immutable monthly objects and pinned logical collections.

Independent identity verification currently publishes its reusable proof after
the full bounded phase, not after every internal partition. Record the measured
cost of that unfinished phase and budget its possible recovery honestly; do not
assume uncheckpointed comparison progress survives a stop. Fine-grained proof
changes, if justified by measurements, belong in a separately approved queue
implementation proposal rather than a silent change to this running verifier.

Final per-month and aggregate queue budgets remain provisional until May/June
terminal results and the separately authorized first new-archive pilot exist.
The raw acquisition/parser path, retained storage, active scratch, authentication,
publication, failed-attempt debt and recovery headroom need separate accounting.
The recorded 21-archive payload is not a proven total-disk or runtime envelope.

### Required queue interface before acquisition

Targeted code inspection confirms a remaining prerequisite beyond cached May/June
migration. `src/v2/cli.py:61` exposes the initial April command path and its
registry/run-id restrictions; its ingestion call at line 109 still uses the
legacy engine. The incremental path in `src/v2/data/ingest.py:563` calls
`finalize_ledger` over cumulative source inputs and writes physical projections.
`source_once_integration.py:174` instead admits retained accepted objects; it is
not a new-archive acquisition/parse interface.

Therefore **NEW_RAW_TO_SOURCE_ONCE_ADAPTER_NOT_VERIFIED** remains a prerequisite
for the 21-month queue. Successful May/June migration alone must not authorize
running the legacy cumulative-output loop for those months.

The smallest subsequent implementation proposal is a bounded adapter using the
existing safe ZIP/CSV reader, canonical writer, complete source-proof envelope,
resource accounting and `publish_collection`. It must stream each new archive
once into one immutable all-occurrence monthly object, finalize genuine member
EOF/hash provenance, then append a pinned identity generation without copying
the historical collection. Reuse verified monthly objects on cache hits.

Before real queue execution, synthetic tests must cover first/new month,
out-of-order admission, late conflicts, missing IDs, timestamp quarantine,
checkpoint interruption, cache invalidation and refusal of legacy/unpinned
parent inputs. A separately authorized first missing-month pilot must measure
download, parsing, identity, independent verification, authentication, publication
and recovery costs. Cached-only migration timings do not measure that full path.
Keep this prerequisite inside Stage 1; add no stages or dependencies by default.
This section proposes the next scope only and authorizes no implementation or
source acquisition during the current May/June grant.

Subsequent owner authority now permits the bounded May/June cached source-once
integration described in `may_june_source_once_authorization.json`. That worker
is now stopped at May's runtime boundary; both new monthly acceptances remain pending.
See `may_june_source_once_progress.md`. This does not authorize acquisition,
cleanup or execution of any remaining month. Earlier unapproved timing/retention
proposals below remain historical; do not restart the completed April pilot.

The subsequent owner-approved ordering correction and one additional initial
identity build **passed**. The accepted April source-once manifest is under
`data/v2/stage1/source_once_april_pilot_2/accepted/`; no source object was copied
or CSV reparsed. `april_ordering_closure.json` and `april_ordering_execution.md`
record full projection/identity/cache/publication proof and all failed debt.
At that April checkpoint, `april_ordering_followon_proposal.md` estimated May
4 hours / June 6 hours, then not approved or executed. The subsequent bounded
owner approval above now governs that migration. Remaining 21-month acquisition is still
not ready or authorized. The old 2/4-hour queue tiers and final-window estimates
below must be recalibrated, not activated from this pilot.

### Historical first-pilot outcome

The owner approved and the agent ran the April-only bridge/budget pilot, with
**21 GiB total retained / 18 GiB additional**, not the earlier proposed 22/19-GiB
figures below. These approved values govern the completed attempt. The pilot is
**BLOCKED** on an uncheckpointed identity after physical ordinal ordering failed;
no pilot manifest was accepted. Legacy April/May/June acceptance is unchanged.
See `april_source_once_pilot_report.md`, `april_source_once_result.json` and
`source_once_followon_proposal.md` for current evidence and required next authority.
Do not execute the historical kickoff text below: a new initial build requires
explicit approval and evidence-preserving handling of the failed identity.
The remaining 21-month queue is still neither ready nor authorized. Earlier
planning envelopes below remain uncalibrated; they are not current grants.

## Earlier proposal and historical rationale

Status: **PROPOSAL ONLY — no acquisition, pilot or further source processing is
authorized by this plan.** Keep Stages 0–8, V1, scientific contracts and the
24-month target unchanged. June admission and its final measured costs must be
recorded before this proposal is treated as the next handoff.

Current readiness, 2026-10-23: June is now accepted SOURCE_SNAPSHOT_ONLY after
its separately approved verification extension; see
`june_verification_extension_closure.json`. April/May acceptance and every failed
receipt remain unchanged. This plan is ready for review, but **the 21-month queue
is not ready or authorized to run**. The next prerequisite is the authentic
source-once proof/budget bridge and separately approved April-only zero-CSV pilot.
No planned budget below grants execution authority, and unused June time does
not transfer to the pilot or another month.

## 1. Exact inventory and reuse

Canonical inventory: `source_inventory.json`, exactly 24 unique months from
October 2024 through September 2026. Reuse authenticated original April, May and
June ZIPs; never use V1-derived station-hour/model outputs as ground truth.
March/November partial samples do not replace complete archives.

The remaining 21 months, in proposed acquisition/admission order, are below.
URLs follow `https://s3.amazonaws.com/tripdata/YYYYMM-citibike-tripdata.zip` and
are individually recorded in the inventory. Sizes are previously recorded
listing observations, **not newly refreshed availability or row-count evidence**.

| Month | Recorded ZIP bytes |
| --- | ---: |
| 2024-10 | 1,006,602,893 |
| 2024-11 | 724,347,545 |
| 2024-12 | 450,806,412 |
| 2025-01 | 414,213,312 |
| 2025-02 | 396,008,433 |
| 2025-03 | 618,260,276 |
| 2025-04 | 727,249,076 |
| 2025-05 | 844,446,636 |
| 2025-06 | 929,043,436 |
| 2025-07 | 973,875,638 |
| 2025-08 | 1,000,258,641 |
| 2025-09 | 1,032,411,368 |
| 2025-10 | 924,115,389 |
| 2025-11 | 667,113,932 |
| 2025-12 | 407,790,791 |
| 2026-01 | 353,829,139 |
| 2026-02 | 237,639,864 |
| 2026-03 | 574,841,304 |
| 2026-07 | 974,302,094 |
| 2026-08 | 1,024,034,405 |
| 2026-09 | 972,151,835 |

Total recorded missing payload: **15,253,342,419 bytes**. Preserve admission
order April, May, June, then the listed backfill order. Earlier event months do
not renumber established occurrence ordinals or replace first-admitted duplicate
representatives. Out-of-order admission is not chronological model splitting.

## 2. Smallest next implementation/pilot batch

Before another download, implement only the authentic legacy-source-proof bridge
and durable budget adapter needed to call existing `publish_collection` and
`read_collection`. The library currently has synthetic proof, not authentic
pipeline integration. Do not build a second ingestion or identity framework.

First pilot: **April only, zero CSV decoding, downloads or full-output copies**.
Use the original accepted April all-occurrence canonical object, not the later
June collection's April partition: the later partition excludes late conflicts.
April's original source/row proof must establish that its canonical object really
contains all 3,860,371 source occurrences. A matching filename is insufficient.
May/June migration is a separate, conditional follow-on, not part of this pilot.

The bridge must pin original ZIP/member EOF/CRC/hash/row receipts, original
transformation and timezone lineage, current verifier lineage, the source object
hash and original raw JSON, and a precise parsed-cache key. Old snapshot hashes
remain frozen. No old proof may acquire fabricated or backdated evidence.

Proposed pilot grant, **not approved**:

- One existing April object; zero additional source rows/reservations/downloads.
- Up to 7,200 processing seconds, including canonical-field revalidation,
  identity generation, independent checks, hashes, reader/cache verification,
  publication and recovery. Small-fixture speed does not prove this clock fits.
- Up to 5 GiB new pilot working set, including failed files and scratch; identity
  allocation at most 1 GiB; SQLite rollback allowance up to 2 GiB; DuckDB spill
  at most 1 GiB, plus declared buffers. Refuse each phase before allocation if its
  actual worst-case sum cannot fit.
- Proposed aggregate Stage 1 retained cap 22 GiB and combined additional cap
  19 GiB against the original 3,123,535,560-byte baseline. These are prospective
  pilot-only amendments, not automatic changes to June's grant. Recalculate
  required headroom from the final June footprint before requesting approval.
- Keep RSS 2 GiB, 10 GiB free disk, 1 GiB available RAM at launch and 512 MiB
  runtime reserve. No cleanup or physical relocation to conceal accounting.

The earlier 512-MiB/2.75-GiB pilot proposal was not a demonstrated full-April
bound. The new SQLite generation also retains per-occurrence provenance, unlike
the old identity-only ledger. The proposed larger bounded allocation includes
that cost and worst-case journal/spill reservations; it remains an unverified
safety envelope, not a promise of successful fit. Reconcile exact headroom before
approval rather than retrying automatically after allocator refusal.

Pilot acceptance: exact source/member population and canonical-field agreement;
complete directional reconciliation through the logical reader; unchanged source
objects and old manifests; immutable identity generation with explicit pinned
parent chain; descriptor/proof/COMPLETE anchors; authenticated cache hit with zero
CSV rows; interruption recovery with inherited debt; measured peak RSS, disk and
phase times. A source-proof or capacity failure is BLOCKED, not a reason to parse
the CSV again. Use synthetic late-conflict, missing-ID and out-of-order fixtures;
do not alter authentic data to manufacture those cases.

## 3. Source-once integration after the pilot

After an approved successful pilot, bridge May's and June's **staging all-source
objects** and original proof chains separately under new explicit budgets. Reuse
the existing ordinals. Every generation pins its predecessor and immutable
identity delta; old-generation reads must reproduce their original decisions.
Compare the final three-month logical population against the accepted physical
snapshot, including all conflicting variants and the independent quality ledger.

For new months, extend the existing safe reader/canonical conversion to publish
one immutable monthly all-occurrence object and authenticated source proof, then
call the same collection publisher. Do not invoke the legacy full-history
materializer for each new month. Persist the source checkpoint before identity
or verification work. Target/mapping/verifier-only changes invalidate only
dependent artifacts, not unchanged target-independent parsed data.

Each new batch owns durable accounting linked to the prior accepted collection
and immutable cumulative receipt. Charge logical CSV records before decoding,
including EOF/failed reservations, retries and rereads. Preserve the existing
22,516,000 reservations and all historical time debt. Parent cache verification
must not decode source rows. Never silently borrow another month's allowance.

The budget adapter must distinguish the encompassing collection root required by
`publish_collection` from active-month working-set ownership. Applying an 8-GiB
monthly cap to the entire growing collection would fail later months incorrectly.
Count all generations in the aggregate retained cap, but meter the active
monthly object/delta/scratch separately without hiding older files. Prove this
with a synthetic parent larger than the active-month allowance before rollout.

Use `data/v2/stage1` as the manifest boundary with direct-child generation
directories, so original authenticated April/May/June objects remain inside that
boundary without copies. The publisher requires `guard.path` to encompass this
root. The adapter therefore enforces the aggregate 22-GiB pilot cap there and
the active-pilot 5-GiB ownership cap separately. Do not blindly reuse
`BatchGuard`'s `path.parent` aggregate scan: it would meter `data/v2` rather than
the intended Stage 1 root. Pin exact roots, object ownership and original-baseline
debt, and test refusal without introducing a second budget registry.

## 4. Rolling acquisition, not an upfront bulk launch

After separate acquisition approval, refresh official metadata before transfer:
proposed 16 MiB cumulative metadata bytes, 2 MiB per response, 30-second timeout,
at most two attempts per URL and 48 requests overall. Missing-size/range support
must fail closed rather than triggering an accidental full download. Record
local observations separately from provider evidence; ETags are not guaranteed
provider SHA-256 checksums.

Use one active transfer and at most one verified ready archive. One ingest writer
at a time; start without overlapping ingestion and acquisition until the pilot
demonstrates aggregate accounting/resource behavior. Recheck caches first.
Resume only a pinned partial with validated server version/range semantics;
otherwise preserve the failure and stop rather than concatenate unknown bytes.
Never extract arbitrary ZIP paths. Verify full ZIP identity and every expected
member, schema, CRC, decoded EOF and hash before accepting that month's proof.

Proposed future acquisition cap: **20 GiB cumulative downloaded bytes**, covering
the recorded 15.25-GB payload plus failures/partials/retries. Retained raw storage
is a separate measurement: the three cached ZIPs plus recorded missing payload
total 17,386,157,706 bytes. This is not a guarantee of unchanged remote sizes.
Do not delete raw inputs or failed datasets without separately approved exact-file
dependency-aware cleanup. Retained conflicts and every failure receipt remain.

## 5. Processing budgets and admission gates

`remaining21_budget_proposal.md` preserves the measured legacy costs and the
rejected repeated-snapshot approach. June's final admission report supplies actual
correspondence, typed/cache and publication costs. Do not extrapolate legacy
full-history copying costs as source-once throughput, or claim a 2–4-hour/80-GiB
envelope has been demonstrated.

Historical observed cost: the earlier attempted full-population correspondence spent
2,982.111188 seconds before completing; last observed progress was 11.5 million
of 13.939717 million occurrences. This is not a complete throughput benchmark.
Authentication/descriptor/identity reuse took approximately 20.689/6.746/50.488
seconds; June typed/cache/publication still have no completed authentic timings.
The exhausted 3,062-second remainder is not a defensible fresh full-run budget.
`next_june_admission_proposal.md` separates that prerequisite from this queue.

That earlier prerequisite is now closed by the June verification extension.
The old 11.5M prefix was not reusable proof: comparison restarted at row 1.
Bounded batch materialization and 140 durable authenticated range checkpoints
now prevent an ordinary interruption from discarding completed field checks.
Complete June correspondence, including aggregate counts and ordered logical
digest, took **2,386.424835 seconds**; typed verification **254.728409**; file/code
preservation **67.580188**; independent cache verification **227.601425**;
publication **0.124160**. Authentication/descriptor/export reuse took about
25.504/10.827/0.574 seconds. Total new charge, including startup, checkpoint I/O
and ten seconds reserved for preflight, was **2,985.67375419999 seconds**.
These authentic timings supersede the previous absence of typed/cache evidence.

Current cumulative Stage 1 debt is **22,173.271680399776 seconds** and 22,516,000
row reservations. June's unused 2,414.32624580001 seconds cannot subsidize the
pilot/queue. Final retained Stage 1 is **16,228,129,038 bytes**; sampled June peak
**8,825,353,119 bytes** and RSS **1,692,553,216 bytes**. The proposed pilot's 5-GiB
active envelope would exceed the existing 18-GiB aggregate cap, so its separately
proposed 22-GiB/19-GiB aggregate/additional amendments still require approval.

Do not translate this legacy full-collection verification rate into source-once
monthly throughput: the run checked 13.94M cumulative occurrences, not just
June's 5.38M new rows. Repeated wide joins were removed, but copying or validating
every old wide row on every admission still scales poorly. The authentic pilot
must measure source-proof bridging, immutable object/generation publication,
conflict-aware reader agreement, cache and recovery separately. Derive queue
budgets from those end-to-end measurements with the proposed 25% headroom, not
ZIP sizes or parsing-only timings. Do not weaken the final full-window gate.

After pilot measurements, propose exact per-month rows, time and phase-space
before activation. Provisional planning envelopes only: typical month up to
6 million row reservations, 2 hours; larger admitted month up to 10 million reservations,
4 hours; one final full-window exact verification up to 10 hours. Include
reservation rounding/EOF debt and at least 25% explicit finalization/recovery
time headroom inside each approved cap. These bounds are not completeness
criteria. Unknown row populations must not be invented from ZIP size.

If the owner later approves these tiers for the whole queue, select and record
the applicable preapproved tier before each month without routine confirmations.
The upper 21-month envelope is 210,000,000 additional reservations and
232,516,000 cumulative, including old failures; all EOF/rounding/failed debt must
fit inside those ceilings. The 94-hour upper time envelope includes final-window
verification but excludes the separately authorized pilot/migration batches.
These numerical ceilings do not establish that every month or all retained data
will fit; revise the proposal from pilot evidence before seeking execution approval.

Provisional remaining-history retained cap 80 GiB, active-month working set
8 GiB and raw-acquisition cap 20 GiB require approval and current-drive preflight.
Count old 16+ GB Stage 1 artifacts, monthly objects, identity deltas, source proofs,
scratch and retained failures once each; raw ZIP storage is separate. Project
`current retained + new monthly objects + new deltas + max active scratch +
retained failed growth`, not 24 copied historical collections. Available disk
must also cover raw growth and the 10-GiB reserve. The 52–94-hour aggregate
envelope is a proposal, not measured capacity or current authorization.

Every monthly gate requires exact member/row/outcome/endpoint reconciliation,
cross-month duplicate/conflict decisions, unchanged previously accepted bytes,
authenticated outputs, cache validation and atomic publication. Stop for missing
authority/evidence, integrity failures, allocator/resource refusal or exhausted
limits. Fix routine implementation defects within the same approved debt-aware
budget; reuse authenticated completed proofs rather than restart source parsing.

Full Stage 1 admission requires all 24 unique target months and the canonical
full-history integrity gate, not just three accepted snapshots. Source-month
provenance is not event-month coverage: enumerate cross-month endpoints and the
archive contribution rule, especially outer October/September boundaries.
Additional boundary-source acquisition, if genuinely required, needs its own
approval and must not silently change the 24 target-month inventory. Historical
station validity remains Stage 2 engineering; affected production labels/models
remain ineligible until historical identity and calendar coverage are proven.
No Stage 2, training, PostgreSQL, public raw-data release or Git action is implied.

## 6. Historical next authorization prompt — closed; do not execute

```text
Implement the minimal authenticated legacy-source-proof bridge and durable
source-once budget integration described in remaining21_execution_plan.md.
Preserve the accepted June receipt, V1, all original snapshots and failed debt.
Use existing Parquet/SQLite/DuckDB, publisher and explicit manifest-bound reader.
Run focused synthetic provenance, conflict, cache, interruption and budget tests.

Authorize only the April zero-CSV pilot: 7200 processing seconds, 5 GiB active
pilot disk, 1 GiB SQLite identity allocation, up to 2 GiB rollback journal and
1 GiB DuckDB spill; 22 GiB aggregate Stage 1 disk and 19 GiB additional against
the original 3123535560-byte baseline; RSS 2 GiB, free disk 10 GiB, available
RAM 1 GiB at launch and 512 MiB during execution. Record the separate grant and
inherited debt prospectively. Recalculate headroom first and stop if any
approved limit or source-proof requirement fails. No new CSV reservations.
Do not copy whole outputs or reparse CSV, download, clean up, process May/June
migration, acquire the remaining 21 months, mutate Git or start Stage 2.
Return measured pilot costs and exact follow-on batch/acquisition budgets.
```

Required owner decision: approve the stated pilot scope and reconciled numeric
limits, or revise them. Larger acquisition/ingestion budgets remain separate.
Routine implementation confirmations are unnecessary within an approved batch.
