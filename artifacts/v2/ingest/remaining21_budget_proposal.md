# Remaining 21 months — measured-cost budget proposal

Latest disposition, 2026-10-23: June is accepted SOURCE_SNAPSHOT_ONLY under the
separate 90-minute verification extension. New charge 2,985.67375419999 seconds;
no CSV reparse or download. `june_verification_extension_closure.json` contains
measured full correspondence, typed/cache, authentication and publication costs.
The updated `remaining21_execution_plan.md` is the current proposal. The older
failure/budget sections below are historical, not an outstanding June approval
request. No remaining-month acquisition, pilot or ingestion is authorized.

Historical planning handoff: `remaining21_execution_plan.md` supersedes the next-step
decisions in this historical proposal. ADR-0010's source-once implementation and
synthetic validation are completed, but authentic provenance/budget integration
and a pilot are not. The separate June 10-GiB continuation has now stopped at its
runtime boundary; see `june_admission_closure.json`. The old disk overshoot and
all failed accounting remain preserved. No remaining-month execution is approved.

Status: **PLANNING ONLY**. No source acquisition, other-month processing, storage
migration, cleanup or architecture change is authorized by this document.

## Current result and next June decision

April/May source-only snapshots remain accepted. June source and identity
authentication and full finalization completed, but typed verification hit the
8-GiB monthly disk boundary. June is not accepted. See
`june_finalization_closure.json` for actual values and recorded overshoot.

The extension used 1,737.8410190999275 seconds; **3,062.1589809000725 seconds remain
unused**. No extra runtime or CSV rows are currently proposed. The next practical
decision is a **June-only 8 -> 10 GiB working-set amendment**, keeping overall
retained Stage 1 at 18 GiB and combined additional disk at 14 GiB. This prospective
change would not retroactively erase the old boundary breach. Preserve all failed
outputs, receipts and spill; do not move files merely to hide their accounting.

Known June bytes are 8,629,132,249, including 347,668,480 spill bytes. Preserving
that footprint while permitting a fresh configured 1-GiB spill allowance and
bounded comparison scratch needs more than 8 GiB. Ten GiB is practical headroom,
not a proven mathematical minimum or completion guarantee.

Before continuation: profile/fix exact bounded verification, reserve worst-case
scratch before launching each phase, authenticate the saved phase proofs, earn
the missing output correspondence without CSV decoding, and durably pin an output
manifest BEFORE typed verification. The old hash list was not saved; it cannot be
invented. Reuse the complete output files only after valid checks. Do not repeat
source parsing, identity proof or finalization unnecessarily. Stop at acceptance
or the amended boundary. No additional month or Stage 2 follows automatically.

## Observed costs, not forecasts

| Measured operation | Actual size | Seconds | Approximate cost |
| --- | ---: | ---: | ---: |
| Original June CSV conversion plus identity writes | 5.384468 M new rows | 1,540.771 | 286 s/M new |
| Original cached-parent identity seeding | 8.555249 M old rows | 1,135.730 | 133 s/M history |
| Accepted May parent authentication | 8.555249 M old rows | 108.389 | 12.7 s/M history |
| June recovery identity proof | 13.939717 M total | 493.694 | 35.4 s/M total |
| June recovery complete finalization | 13.939717 M total | 1,199.939 | 86.1 s/M total |
| Accepted May typed verification | 8.555249 M total | 110.553 | 12.9 s/M total |
| Accepted May private cache verification | 8.555249 M total | 113.176 | 13.2 s/M total |
| June completed output hashing | 4,157,528,764 bytes | 5.522 | 1.4 s/GB output |
| June source/recipe/preservation-byte authentication | Multiple input/evidence files | 19.919 | Aggregate measurement |

June typed verification has **no completed timing**. The interrupted phase and
May timings do not prove that global distinct/provenance queries scale to the full
history under 512-MB DuckDB memory/1-GiB spill. The exact spilling query was not
recorded; global unbounded aggregations are a candidate to inspect, not a proven
specific culprit. Exact bounded aggregations and allocator-enforced scratch
reservations are prerequisites, not optional quality-gate removal.

Current source-cache cost is about 189 bytes/new row; new complete collection
output is about 298 bytes/occurrence. The existing June identity ledger is about
68 bytes/occurrence. These are machine/data/layout observations, not universal
compression or throughput guarantees. DST months, schema changes, device
contention and different row lengths can change costs.

## Inventory and download envelope

Exactly 24 unique source months remain in the plan: October 2024–September 2026.
Three full original ZIPs are cached. The 21 missing full archives below have
**recorded** official-listing sizes totaling **15,253,342,419 bytes
(14.206 GiB)**. These were not remotely refreshed in this task.
March/November partial samples are not complete archives. Always reuse any valid
identical cached ZIP discovered before acquisition; V1 derived tables are not
ground truth.

Proposed future acquisition envelope: **20 GiB cumulative downloaded bytes**,
including failed/partial requests and retries, against the recorded 14.2-GiB
payload. This is not an acquisition approval. Start with official metadata and
bounded central-directory investigation, proposed total **16 MiB**, per-response
limit 2 MiB, timeout 30 seconds and at most two recorded attempts. Unsupported
range requests must not become accidental full downloads. Admit exact archive/
member lists, uncompressed sizes, schemas, hashes and rights before parsing.

ZIP size is not row count: April is compressed differently from cached May/June.
Do not infer exact rows for these 21 months from compressed bytes. Recompute
per-month source and processing caps from admitted metadata; any proposed ceiling
remains a safety bound, not proof of dataset adequacy.

## Option A — retain repeated full-history snapshots (not recommended)

For a conservative planning model, let R be newly parsed million rows, H the
already admitted history in million rows, and C = H + R. Use:

`base_seconds = 286*R + 153*H + 140*C + 200`

The 153*H term includes cached ID seeding plus an inflated parent-authentication
allowance; 140*C reserves 100 seconds/M for finalization and 40 seconds/M for the
two complete typed/cache verifications. These are planning coefficients, not
verified guarantees. Then add **max(50% of base, 3,600 seconds)** for charged
checkpoint recovery and fixed overhead; round the cap up to whole hours. This
does not authorize automatic source reparses. Any actual admitted cap must include
all hashing, authentication, recovery, publication and failed time.

The table is an explicit **4.5-million-new-rows/month scenario**, not an estimate
that each source month contains that many rows. It assumes chronological processing
of the missing months after the cached batch. Runtime limits are illustrative;
metadata-based row allowances and corrected bounded validation are still required.

| Missing source month | Recorded ZIP GiB | History before batch, M rows | Illustrative full batch + recovery cap |
| --- | ---: | ---: | ---: |
| 2024-10 | 0.937 | 13.94 | 3 h |
| 2024-11 | 0.675 | 18.44 | 4 h |
| 2024-12 | 0.420 | 22.94 | 4 h |
| 2025-01 | 0.386 | 27.44 | 5 h |
| 2025-02 | 0.369 | 31.94 | 5 h |
| 2025-03 | 0.576 | 36.44 | 6 h |
| 2025-04 | 0.677 | 40.94 | 6 h |
| 2025-05 | 0.786 | 45.44 | 7 h |
| 2025-06 | 0.865 | 49.94 | 7 h |
| 2025-07 | 0.907 | 54.44 | 8 h |
| 2025-08 | 0.932 | 58.94 | 9 h |
| 2025-09 | 0.962 | 63.44 | 9 h |
| 2025-10 | 0.861 | 67.94 | 10 h |
| 2025-11 | 0.621 | 72.44 | 10 h |
| 2025-12 | 0.380 | 76.94 | 11 h |
| 2026-01 | 0.330 | 81.44 | 11 h |
| 2026-02 | 0.221 | 85.94 | 12 h |
| 2026-03 | 0.535 | 90.44 | 12 h |
| 2026-07 | 0.907 | 94.94 | 13 h |
| 2026-08 | 0.954 | 99.44 | 14 h |
| 2026-09 | 0.905 | 103.94 | 14 h |

Scenario totals: 108.44 M final occurrences, **180 capped processing
hours** across the remaining batches, excluding acquisition and any independent
final-window admission pass. This is reserved headroom, not predicted wall time.

At roughly 300 MB of output and 68 MB of identity state per million cumulative
occurrences, keeping every repeated full-history collection plus each source cache
projects about **524 GB retained Stage 1 data** in this scenario,
before the roughly 15.3-GB remaining raw ZIP payload and extra scratch/failures.
Even a 2-M-new-rows/month scenario is roughly 300 GB. This cannot fit the existing
18-GiB retained cap or the observed local free space. Increasing only the monthly
clock would repeat the blocker. Do not launch this layout for all 21 months.

## Option B — source-once ingestion and versioned logical collections (recommended proposal)

Seek owner approval for a narrow Stage 1 storage/retention amendment before changing
canonical requirements. Keep Stages 0–8, scientific targets, immutable provenance
and all source-quality gates unchanged. Reuse installed Parquet/SQLite/DuckDB.

- Parse each admitted month once into immutable target-independent source caches.
- Produce per-month endpoint/occurrence artifacts once; use hash-versioned logical
  manifests and explicit global conflicting-ID exclusions instead of copying every
  historical wide row after each monthly admission.
- Preserve all conflicting variants as quarantined evidence and ensure every
  collection reader applies exclusions. No first-/last-write-wins. Prove this with
  cross-month tests before relying on the layout.
- Maintain authenticated, bounded global identity state without re-seeding the
  entire history for each month. Keep frozen accepted manifests and old failure
  evidence; no unapproved destructive cleanup.
- Run full-history exact admission checks once at the declared gate/release, or
  when invalidation genuinely requires it, rather than materializing 24 copies.
  Cache hits must still authenticate bytes and transformation/quality lineage.

Proposed planning envelopes, **not execution authorization**:

| Component | Proposed envelope | Conditions |
| --- | --- | --- |
| Typical source month, up to an admitted 6 M new-row ceiling | 2 h total | Includes conversion, identity updates, finalization, hashes, two validations, publication and checkpoint-recovery headroom |
| Larger admitted month, 6–10 M rows | 4 h total | Metadata and schema preflight first; stop if the actual ceiling is inadequate |
| Full-window final exact admission | 10 h | Bounded verification demonstrated before the run; no global unbounded DISTINCT/sort assumption |
| New-month working set | 8 GiB | Includes that month's scratch, failed attempts and output; no hidden full-history copies |
| Retained Stage 1 data | 80 GiB | Explicit new approval, all old failures included, local footprint prototype first |
| Future raw acquisition | 20 GiB cumulative | Failed/partial bytes charged, compatible cached archives reused |
| Process-tree RSS / free disk / available RAM | 2 GiB / 10 GiB / 1 GiB start, 512 MiB runtime | Unchanged safeguards |

This suggests a **52-hour cap** for 21 typical 2-hour batches plus a 10-hour final
admission, or **94 hours** if all 21 require the larger 4-hour cap. These are
proposed envelopes for an unimplemented storage strategy, not observed timings
or a promise. Per-month metadata must select and justify an envelope before source
processing; do not approve or reserve all rows merely from this report.

A provisional parsed-row safety cap may be bounded at 10 M per month, with EOF
reservations included, but it is not a universal schema/source contract. No
automatic CSV reparse is proposed. Preserve the current 22,516,000 cumulative
reservations and every future failed reservation; do not reset accounting when
changing layouts. If a valid month cannot fit, request that exact adjustment
instead of skipping the month or silently changing the 24-month target.

The 80-GiB retained + 20-GiB raw envelope needs current-drive preflight before
approval. The observed roughly 108-GiB free space plus existing retained data
suggests this may fit while preserving a 10-GiB reserve, but other applications,
archive versions and actual compression can change it. No paid service is required
by this proposal; existing ₹0 mandatory recurring hosting remains unchanged.

## Required decisions and next boundary

1. Close June under an explicitly amended working-set limit and its existing
   unused time; no extra source rows, downloads or full-output copies.
2. Approve or reject the source-once/logical-collection storage amendment and exact
   retained/acquisition caps. Do not silently edit the canonical plan from this
   proposal. No new stage, dependency, CI workflow, training or PostgreSQL write.
3. After a synthetic storage/cache/conflict proof and metadata admission, authorize
   only the next bounded source batch. Keep all 24 months, historical identity and
   calendar completeness gates explicit. Station-history engineering and modeling
   remain separately authorized later stages.

No reference research was restarted and no source acquisition was executed here.
