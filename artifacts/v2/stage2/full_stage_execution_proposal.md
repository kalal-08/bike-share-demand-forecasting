# Stage 2 research completion: bounded execution proposal

## Current acceptance — 2026-11-01: PASS_RESEARCH_SCOPE (V3)

Stage 2 is complete for ADR-0011's `SOURCE_SNAPSHOT_RECORDED_IDS_V1` research
contract. Stage 0 remains CONDITIONAL_PASS and accepted Stage 1 is preserved.
Stage 3 has not started and requires separate authorization.

The V3 accepted manifest is `data/v2/stage2/full_stage_20261101_v3/accepted/manifest.json`
(SHA-256 `f0e5a684e4276b64ad705f5eaaa78fd584a95356273ac03e2747e82d01553648`).
Its authentic admission and post-cleanup reader receipts support all five research
gates: 24 source months, 92,085,994 physical source occurrences, 100 frozen
training-selected raw IDs and 3,504,000 station-hour-direction rows. Independent
panel comparison found zero differences. The cohort hash is
`b690012a60efc552cc8bb94e8de6d72da9689a1faec73899d951a1eb41146c6d`.
See `artifacts/v2/stage2/stage2_v3_closure.json` for current metrics and receipts.

The separate cleanup retired 5,296 dependency-cleared Parquet files, freeing
3,743,002,208 bytes (3.49 GiB). All 107 protected pins and the source budget remained
unchanged. V1, raw/Stage 1 objects, accepted V3 files, accounting, code snapshots,
compact historical evidence and imported legacy helpers remain. Historical v1/v2
bulk is retired and cannot be reproduced in full from its retained files; its
reported PASS claims remain withdrawn. The normal V3 reader returned all
3,504,000 rows after cleanup with zero source reparse. Final focused regression:
82 passed in 38.76 seconds; earlier overlapping runs are not added to that total.

This verifies snapshot-recorded ID activity, not historical physical-station
validity, calendar-total demand, observed inventory or provider-confirmed timezone.
Original unsupported counts remain NULL. Timestamp semantics remain
OWNER_APPROVED_PROVISIONAL. No downloads, dependency or database changes, Git
mutations, training or Stage 3 execution occurred. Both execution grants are
closed; remaining headroom does not authorize another run.

## Historical proposal text — not active execution authority

## Historical V3 proposal — approved, executed and now closed

The scope below is historical. V1/v2 ran but their PASS claims are withdrawn;
both runtime grants are closed. Only synthetic implementation is authorized now.
Do not initialize a real V3 grant from this document or reuse old allowances.

The replacement entry point is `scripts/stage2_repair_v3.py`. It reads accepted
monthly Parquet, not ZIP/CSV, and excludes v1/v2 cohort/panel outputs as inputs.
Nominal source reservations for one complete repair are 150,844,846: 58,758,852
training-source occurrences plus 92,085,994 full-scope occurrences. These totals
reuse the previous metadata inventory; they have not been rescanned here.

A proposed fresh ceiling is 165,000,000 source-read reservations, 330,000,000
endpoint projections, 4,500,000,000 conservative derived-operator reservations,
100,000,000 identity examination reservations, 500,000 point-query SELECTs and
100,000,000 key-generation probes, with at most 10,000 exceptional ride keys.
Identity examination and point probes are distinct counters. The native identity
predicate reaches EOF in every pinned delta; accepted singleton decisions are
implicit, while every repeated/conflicting key is resolved newest-to-oldest.

The derived allowance replaces the old, inadequate 500-million proposal. The
conservative leading reservation is 18 × 117,517,704 training endpoints plus
20 × 92,085,994 full-scope occurrences = 3,957,038,552; it is an operator-read
upper-bound accounting convention, not measured disk reads or a runtime forecast.
Projected partition sizes and extra statistics/publication scans must be checked
before launch. Charge all retries/failures; no refunds or resets.

Proposed physical/runtime ceilings remain 28,800 seconds, 2 GiB aggregate RSS,
16 GiB new repair disk, 16 GiB authentication, at least 10 GiB free disk,
1 GiB available RAM before launch and 512 MiB during execution. Keep the existing
DuckDB 512-MB memory/1-GiB spill bounds. These are proposed stop limits, not proof
of sufficiency. Use 128 training-key partitions, refusing any above 1,250,000
projected endpoints. A failure requires evidence and revised scope, not a silent
budget increase. No new authentic timing or peak-space measurement exists.

Before a future grant, measure current storage/headroom from metadata, account
for coexistence with retained v1/v2 artifacts, and estimate projected/spill/hash
work. Do not infer that the previous 2–4-hour estimate applies to this replacement.
No additional benchmark or authentic scan is authorized by this proposal.

Date: 2026-10-29. Status: implementation/completion scope approved by the latest
owner message; the new numeric authentic-processing grant below is proposed,
not active. The successful April/May pilot and its exhausted source reservations
remain closed and unchanged. No Stage 3 authority is requested.

**Benchmark revision:** `native_benchmark_report.md` supersedes the earlier
three-pass/18-hour proposal. The approved small benchmark passed; the revised
full-stage limits below are still proposed, not authorized. Prefer two-pass native
aggregation over shared compact staging based on the measured comparison.

The April/May pilot's `authorization.json`, `budget.json` and selected-source
scope under `data/v2/stage2/research_pilot_20261028_v1/` are historical evidence
from a closed grant, not active execution authority. Shared-reducer A/B agreement
establishes equivalence only; reference tests provide independent correctness
evidence for their covered cases, not full-history correctness. The proposed
limits are ceilings, not demonstrated full-scale sufficiency.

## Observed preflight

- Branch `stage/0-admission`, HEAD
  `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; preserve all local work.
- The accepted root remains the 24-generation collection ending September 2026,
  SHA-256 `44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`.
- October 2024–September 2026: 92,085,994 physical occurrences in 14,919 row
  groups; 16,318,986,214 compressed Parquet bytes; 60,948,403,008 declared
  uncompressed row-group bytes. The uncompressed figure is cumulative, not RAM.
- October 2024–January 2026 training-source scope: 58,758,852 occurrences,
  3,594 row groups and 10,439,813,020 compressed bytes.
- Pinned identity files total 10,421,243,904 bytes. They remain immutable.
- At the preflight measurement, free disk was 74,934,292,480 bytes and available
  RAM 6,961,909,760 bytes. Refresh these reserves immediately before execution.
- These figures come from manifests, file metadata and Parquet footers. Zero
  trip rows were decoded; no identity contents were scanned in this preflight.
- No Python worker was returned by the process inventory. The previous pilot
  worker's successful exit and retained owner record are preserved.

## Scientific policy to predeclare before authentic execution

Use ADR-0011's research target, never the original unproved physical-station
target. The complete source scope is the pinned 24-month collection. Requested
panel buckets are `2024-10-01T04:00:00Z` through exclusive
`2026-10-01T04:00:00Z`, giving 17,520 UTC hours. Cross-boundary events remain
accounted for outside this panel; source-month names do not establish calendar
completeness.

Retain the existing proposed training choices, without post-hoc relaxation:
training-source months October 2024–January 2026; event buckets from
`2024-10-01T04:00:00Z` through exclusive `2026-02-01T05:00:00Z`; at least 95%
eligible training hours and 1,000 qualifying training endpoints in each direction;
top at most 100 exact source IDs ranked by the smaller directional activity,
then exact ID string. No single-version restriction or physical-validity inference.
Approval of this grant adopts these as predeclared research feasibility choices,
not a claim that the data satisfy them. Stop with diagnostics if no cohort passes.

Training projection and deduplication use only those fixed training inputs and
endpoint event times. The final global conflict vintage cannot select membership.
Do not create an in-memory dictionary of all training rides or a dense hourly
grid for every candidate source ID. Compute sparse training quality/activity,
then materialize hourly rows only for the frozen cohort.

## Minimum implementation and execution sequence

1. Implement and test bounded training-only reconciliation using existing DuckDB,
   Parquet and provenance helpers. Combine duplicate discovery and exact endpoint
   reconciliation in one projected training-source pass, using bounded native
   partitions and exact typed signatures. Do not materialize a whole-history wide
   temporary table. Unique training endpoints must retain the same outcomes. Prove
   equivalence to the small fixture producer, including future-source/event and
   final-conflict mutations. No final-vintage shortcut in cohort selection.
2. Implement a manifest-bound sparse label-decision projection from the existing
   read-only identity generations. Preserve existing representative/conflict rules;
   independently test it against `_lookup`, including late and out-of-order
   conflicts. This is a derived read cache, not a replacement identity generation.
   If completeness of the sparse path is not proved, do not use it.
3. Freeze the real training cohort only after training diagnostics and exact
   reconciliation pass. Stream the declared full source scope to compact,
   provenance-linked directional accounting and a UTC cohort panel. Preserve
   unknown/invalid/out-of-cohort distinctions, timestamp masks and scoped NULL/zero
   semantics. Do not write wide JSON copies of every source endpoint.
4. Independently reconcile year-month/direction/outcome totals against the same
   pinned occurrence population; verify unique panel keys, integer counts,
   original-target NULLs, metadata observations, DST, cache invalidation and
   checkpoint recovery. Publish immutable descriptors and an acceptance marker
   only after all five ADR-0011 research-gate deliverables pass.

Each source phase must have a declared scan plan and durable reservations before
decoding. SQL plans must not silently rescan source relations via repeated joins
or UNION branches. Distinguish source-occurrence reads, derived endpoint visits,
identity records examined and derived-output verification. Charge failed work
without refunds. Checkpoint completed monthly units and authenticated phase proofs;
do not blindly rerun complete passes after failure.

## Proposed separate grant: one approval, no monthly confirmations

| Bound | Proposed hard ceiling |
| --- | ---: |
| Total elapsed execution, implementation/tests/finalization/recovery included | 28,800 seconds (8 hours) |
| Focused synthetic tests within that total | 600 seconds |
| Aggregate processing RSS, including children | 2 GiB, unchanged |
| New Stage 2 disk including failures and scratch | 16 GiB |
| Phase-space envelope within 16 GiB | 8 GiB spill + 4 GiB durable outputs + 2 GiB retained failures/checkpoints + 2 GiB closeout reserve |
| Free disk | At least 10 GiB, unchanged |
| Available RAM | At least 1 GiB before launch / 512 MiB during, unchanged |
| Cumulative file-hash reservations | 16 GiB, relying on valid reused input proofs |
| Physical Parquet source-occurrence reservations | 165,000,000 |
| Endpoint projections from source reads, including excluded/repeated work | 330,000,000 |
| Materialized derived-relation row reads, separately charged | 500,000,000 |
| Read-only identity-record examination reservations | 100,000,000 |
| Derived artifact rows read for verification | 20,000,000 |
| Candidate source IDs | 50,000 |
| Final cohort | At most 100 source IDs |
| Final station-hour-direction panel | At most 4,000,000 rows |
| ZIP/CSV reparsing, downloads, provider contact | Zero |

One training-source pass plus one full source-scope pass reserve
150,844,846 physical occurrences. The 165-million ceiling includes 14,155,154
additional reservations for bounded recovery; it is not permission to repeat
valid proofs. Identity examination has its own reservation ceiling; it is not
silently charged as zero source work. Use smaller actually required phases.

The representative native benchmark's core phases extrapolate linearly to about
58 minutes, before nonlinear spill/cardinality and full gate/finalization costs.
Plan provisionally for 2–4 hours of authentic processing, not a guaranteed ETA.
The eight-hour total ceiling includes implementation, tests and recovery. The
sample already spilled; bounded production partitions and verified coexistence
are prerequisites, not optional performance polish. Shared whole-trip staging
was slower in this one comparison and is not recommended.

The 16-GiB disk envelope is a conservative proposed limit, not measured usage.
It is an explicit increase from the closed pilot's 6-GiB envelope, which is why
it cannot be inferred from approval of the Stage 2 objective alone. Check
worst-case phase coexistence before allocations. Never clean existing artifacts
or exceed a phase's spill/output cap to get PASS.

## Proof reuse, acceptance and stop

Reuse the pilot's authentic input-byte proofs only with matching pinned scope
and verified input identity/metadata continuity. Describe that as proof reuse,
not fresh byte authentication. Changed inputs require fresh charged proofs.
Pin all executed revisions and checkpoint lineage. Preserve old pilot, Stage 1,
V1, failures and counters. Keep data/row-level artifacts local and ignored;
rights review is required before external release.

Record the grant in a new immutable authorization with separate durable counters.
Do not change the closed pilot budget. A scope approval is already recorded;
one approval of the numeric table and predeclared policy is the remaining launch
decision. Routine fixes and authenticated recovery within this grant need no
further approval. Stop on exhaustion, integrity failure, incompatible scientific
requirements or an unproved resource bound. No automatic expansion beyond Stage 2.

Final verdict may be `PASS_RESEARCH_SCOPE` only after the complete amended gate
passes. Original physical identity/calendar-total conditions remain NOT_VERIFIED.
Otherwise report the exact incomplete condition, without weakening thresholds.
No dependencies, cleanup, PostgreSQL writes, Git mutations, models or Stage 3.
