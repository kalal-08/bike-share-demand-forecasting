# Remaining 20 source months — execution proposal

Status: **PROPOSED; NOT AUTHORIZED OR STARTED**. This is a bounded Stage 1 batch
proposal, not a replacement roadmap. Stages 0–8 and scientific contracts remain
unchanged. Read `october_pilot_report.md` and `october_queue_inventory.json` first.
Read `october_reporting_corrections.json` for corrected interpretation of the
original validation's request, payload and disk fields. Historical receipts and
all charges are preserved; this proposal does not authorize execution.

## Verified starting point

October 2024 and April–June 2026 are accepted SOURCE_SNAPSHOT_ONLY collections.
The next explicit parent is October's manifest:
`data/v2/stage1/october_202410_1/accepted/manifest.json`, SHA-256
`2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d`.
Closed cumulative source reservations are 27,672,000. Closed grants, failures,
source objects, code lineage and all four accepted generations must remain intact.

The fresh pilot processed 5,150,054 rows in 89.55 worker minutes, including
11.93 minutes acquisition, 9.92 parsing, 58.71 identity/independent verification,
5.85 endpoint reconciliation and authentication/publication overhead. Cleanup
revision 2 took 163.918 seconds. Implementation, tests and earlier cleanup
diagnosis are separate charged costs, not recurring parsing throughput.

The remaining 20 recorded archive sizes total 14,246,739,526 bytes (13.27 GiB).
Those are historical official metadata observations, not refreshed sizes or
proof of future byte identity. Do not derive exact ride populations from them.
At 20 October-sized workloads, the first-order processing cost is about 30 hours.
Use **30–60 hours as a planning range**, not a promise: row populations, parent
lookup growth, source access, machine contention and recovery can change it.
The proposed safety ceiling below is not a prediction that every month needs it.

## Lean workflow and prerequisites

1. Implement the smallest month-parameterized queue driver using the proven
   acquisition, fresh-source and collection helpers. Do not copy the October
   driver twenty times or create an orchestration framework. Keep each new
   run directly under `data/v2/stage1/` so its explicit parent chain remains
   compatible; do not move any accepted object.
   Test shared/monthly accounting, checkpoint recovery, pinned conflict decisions
   and registered cleanup before acquisition. Start with November 2024, then
   use its measured phase costs to update estimates within the approved ceilings.
   This is the first queue month, not another stage or an extra approval pause.
2. Before launch, record the queue grant, ownership, counters, code version,
   source registry, recovery boundaries and per-phase worst-case space. Verify
   current RAM/free disk and immutable parent/accounting anchors.
3. Inspect caches and bounded official metadata. Reuse compatible verified ZIPs.
   Keep originals in `data/raw/`; partial Stage 0 samples and V1 derived tables
   are not full source archives. Admit actual member sizes/schema before parsing.
4. Acquire at most one active month, with at most one queued raw archive. Start
   sequentially; prefetch is optional and must share the same physical/accounting
   guard. No second active parser or unbounded parallel download queue.
5. Hash/CRC members, parse once into one immutable monthly occurrence object,
   persist EOF/output/ordering proofs, build one identity delta and independently
   verify it. Preserve stable admission ordinals even for earlier calendar months.
6. Reconcile exact outcomes, independent endpoints and affected parent decisions;
   authenticate caches and atomically accept only after all gates pass.
7. After acceptance and closed writers, clean only prospectively registered,
   proven disposable scratch/test files. Preserve exact dependency/path/identity
   checks, exclusive handles and intent/outcome journals; authenticate caches and
   reader access afterward. Then continue automatically to the next month.

The pilot exposed an underestimated identity phase and a cleanup scope-directory
false positive; neither requires changing scientific gates. Before scaling,
benchmark small behavior-preserving opportunities in repeated resource censuses,
unnecessary dataclass deep copies and short-lived SQLite readers. These are
inspection-based candidates, not measured root-cause claims. Adopt only changes
that preserve exact results, guard enforcement, lineage and recovery tests.
Do not restart broad research, install dependencies or weaken authentication.

Run focused/full regressions when code or contracts change. Do not repeat a
large synthetic suite every unchanged month; every month's authentic integrity,
reconciliation, resource, cache and publication gates remain mandatory.

## Reporting batches, not new stages or monthly approvals

| Batch | Source months |
| --- | --- |
| 1 | 2024-11, 2024-12, 2025-01, 2025-02 |
| 2 | 2025-03 through 2025-06 |
| 3 | 2025-07 through 2025-10 |
| 4 | 2025-11, 2025-12, 2026-01, 2026-02 |
| 5 | 2026-03, 2026-07, 2026-08, 2026-09 |

These are exactly 20 distinct months, excluding the four already accepted.
Keep per-month evidence/accounting and five reporting handoffs. A consolidated
approval can allow automatic monthly continuation; reporting is not a fresh
authorization gate. Do not execute even the first month under October's grant.

## Proposed consolidated limits — require owner approval

| Resource | Proposed new queue ceiling |
| --- | --- |
| CSV reservations | 200,000,000 additional; 10,000,000 per month; 227,672,000 cumulative |
| Runtime | 80 hours aggregate, including implementation/tests/acquisition/all verification/recovery/cleanup/handoff |
| Final-window/closeout reserve | 8 hours inside that aggregate; preserve it before starting another month |
| Monthly runtime | Initial 4-hour slice; extend automatically only with demonstrated progress, to at most 6 hours and within the aggregate/reserve |
| New download reservations | 40 GiB aggregate; 2 GiB per month, including metadata and failures |
| Queue-owned new disk, all locations | 60 GiB, including raw/partials, outputs, retained failures, scratch, tests and reports |
| Active-month owned disk | 10 GiB; queued raw at most 2 GiB, also inside the global limits |
| Retained Stage 1 / cumulative additional | 80 GiB / 78 GiB against unchanged original baseline 3,123,535,560 bytes |
| Identity / rollback reservation / DuckDB spill | 2 GiB / 4 GiB / 1 GiB inside the active-month allowance |
| Aggregate processing RSS | 2 GiB, including acquisition/processing children |
| Free disk / available RAM | 10 GiB free; 1 GiB at launch; stop below 512 MiB available RAM |
| ZIP limits | 1 GiB/member, 2 GiB aggregate uncompressed, maximum ratio 100:1 |
| Per-month source requests | At most 6 metadata requests, 20 seconds each, 1 MiB total metadata body; at most 3 archive HTTP attempts including authenticated resumes |

These are new proposed grants, not activated amendments. Monthly allocations
come from the explicitly approved new queue pool, never unused closed grants.
All limits bind simultaneously. No refunds, counter resets, backdating or silent
expansion. Do not launch a phase unless its estimated remaining cost, worst-case
space and reserved closeout fit. Safety ceilings do not establish dataset adequacy.
If actual sources cannot fit, stop rather than skipping difficult months.

### Proposed accounting semantics

The new aggregate clock starts before queue implementation or tests, not at the
first CSV row. Record a durable UTC start, elapsed-clock anchor and authorization
identity. Charge all elapsed time through final handoff, including diagnosis,
recovery and pauses; a restart cannot reset the origin or erase downtime. Fail
closed on clock discontinuity until elapsed debt can be conservatively established.
This is a proposed grant rule, not a change to any closed October grant.

Each monthly clock starts before that month's cache/metadata inspection or
acquisition, including any authorized prefetch, and ends after acceptance,
cleanup and its handoff. Charge retries and recovery to that same month. Generic
driver work and shared tests are charged to the aggregate; month-specific fixes
are charged to both that month and the aggregate, without adding their overlapping
seconds twice to the aggregate. Default to sequential acquisition and processing.

The four-hour slice and six-hour ceiling are limits, not allocations reserved
twenty times in advance. Extend slices only with recorded forward progress.
Before each expensive phase, its remaining estimate and all required monthly
finalization must fit both the monthly ceiling and aggregate remaining allowance
after preserving the eight-hour final-window/closeout reserve. Do not start a
new month by consuming that reserve. Final source-window review and final handoff
may consume it; it is not an automatic monthly retry allowance. Update estimates
after November without increasing limits or claiming later parent-chain scaling
has been demonstrated. An estimate that no longer fits requires stopping.

Disk scopes also bind independently: queue-owned new bytes include raw files
outside `data/v2/stage1/`, while retained Stage 1 bytes cover that directory.
Cumulative additional Stage 1 bytes are the nonnegative difference between
current Stage 1 retained bytes and the unchanged 3,123,535,560-byte baseline.
Measure the queue's ownership baseline separately at activation; never reset the
original Stage 1 baseline. Count each file once within a scope; do not add
overlapping scopes or add a phase reservation again to its actual files. Check
the worst-case additional phase demand against every applicable remaining limit.
Include queue code, reports, tests, failures, raw partials and recovery files in
ownership accounting. Cleanup reduces retained bytes, not lifetime charges.

## Storage projection and retention

The pilot's permanent monthly Parquet plus identity occupy 1,502,853,000 bytes;
its raw ZIP adds 1,006,602,893. Applying that empirical storage ratio to the
remaining recorded ZIP sizes suggests roughly **35.5 GB new permanent storage
across raw and processed locations**. This is an estimate, not row-count proof or
a physical allocation guarantee. Allow approximately 7 GiB active journal/spill
headroom and up to 2 GiB queued raw, without counting accepted permanent files twice.

Post-cleanup Stage 1 was observed at 21,466,780,669 logical bytes; the four raw
ZIPs total 3,139,418,180. At unchanged recorded remote sizes, all 24 originals
would total 17,386,157,706 bytes. Re-measure free space before every batch;
the observed 131,535,101,952 free bytes are not a permanent entitlement.

| Classification | Treatment |
| --- | --- |
| KEEP | Original ZIPs, monthly all-occurrence objects, identity generations, pinned manifests, source/quality/provenance proofs, required recovery caches, frozen code and all resource/failure accounting |
| DISPOSABLE AFTER ACCEPTANCE | Only registered, owned spill/scratch and reproducible test bulk proven unnecessary to every operational reader/recovery dependency |
| NEEDS REVIEW / SEPARATE RELEASE | Old legacy copies, failed identities/backups, unclassified or unregistered files and the six protected June spills (347,668,480 bytes) |

Register all intended disposable artifact kinds before creation. The pilot kept
unregistered/non-allowlisted fixtures rather than retroactively broadening their
ownership grant. Future registrations should be complete from the outset.
Do not interpret every workspace/search-directory descriptor as a data input;
do preserve actual file and explicitly required-directory dependencies.
Unknown paths, reparse points, hard-link uncertainty, live writers or uncertain
deletion outcomes stop the affected cleanup. Never delete directories wholesale,
raw inputs needed for unaccepted work, reusable parsed caches or accepted data.
Cleanup reduces retained bytes, never lifetime charges.

## Acceptance and stop conditions

Each month must reproduce the pilot's complete source/member/row/endpoint and
independent identity proof, including genuine cross-month conflicts and exact
duplicate decisions. Keep pinned generations and old-reader reproducibility.
Do not substitute matching totals or partial samples for exact checks.
Reuse authenticated completed checkpoints. One initial parse and identity build
per month is proposed; an uncheckpointed replacement requires a specific decision,
not a blind retry. Routine defects and checkpoint recovery need no new monthly
confirmation within an approved grant, but integrity/contract/resource boundaries do.

After all 24 months, perform the canonical full-window admission review and report
the actual Stage 1 verdict. Historical station validity/calendar completeness and
production-label eligibility remain unresolved unless independently demonstrated;
Stage 2 owns its approved station/cohort engineering. Preserve the provisional
timezone label, independent known-ID endpoint target, NULL/zero rules, leakage
firewall and separate conservation-safe replay eligibility. Never manufacture
provider confirmation, production ground truth, model skill or operational impact.

Stop after the Stage 1 source-window handoff. No Stage 2, training, PostgreSQL,
dependency/machine changes, deployment, Git mutations or raw-data publication.

## Consolidated continuation prompt — use only after approval

```text
Approve the remaining-20-month Stage 1 queue as specified in
artifacts/v2/ingest/remaining20_execution_plan.md, including its numeric ceilings,
8-hour final-window reserve and prospectively registered post-acceptance scratch
policy. These are new queue limits, not credits from closed grants.

Use goal mode; resume one matching unfinished goal or create one only if none
exists. Verify the actual branch/HEAD, workers, current handoff, October manifest
2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d and
27,672,000 inherited reservations before execution. Preserve all existing work.
Apply the accounting semantics in this plan: charge implementation and all
elapsed recovery/pause time, start monthly clocks before source inspection,
preserve the eight-hour aggregate reserve and enforce each distinct disk scope.

Implement only the minimal generic queue wiring and proven routine improvements
using existing helpers. Test exact behavior/resource/recovery equivalence and
freeze actual code lineage before authentic work. Process only the 20 listed
months, beginning with November 2024 and updating estimates from its measurements,
using one active month and at most one queued raw archive. Reuse valid
cached ZIPs; store originals once in data/raw and never use V1 derived outputs
as source truth. Refresh bounded official metadata before admitting each source.

Keep separate monthly and cumulative accounting. Preserve every failed charge;
no resets, refunds, backdating or silent limit expansion. Maintain independent
timestamp/endpoint/NULL, identity/conflict, source-completeness and replay
safeguards. Finish exact verification, authenticated cache reuse and atomic
acceptance before cleanup or the next month. Retain raw/data/provenance/code
and accounting; delete only registered disposable exact files after dependency,
writer, boundary, identity/hash and journal checks. Verify readers afterward.

Continue automatically between months within the approved pool; report the five
batches without routine approval pauses. Reuse valid durable checkpoints and
fix scoped defects without weakening checks. Stop for genuine integrity,
resource, contract or unsupported-recovery boundaries. Do not skip months or
pretend every source fits. Do not automatically rebuild uncheckpointed identities
or reparse accepted source rows.

Complete final full-window Stage 1 verification and an honest verdict/handoff.
Do not claim production labels or full-stage PASS without its actual evidence.
No Stage 2, models, PostgreSQL, dependencies, deployment, Git mutations or raw
publication. Stop after the Stage 1 handoff or a genuine approved boundary.
```
