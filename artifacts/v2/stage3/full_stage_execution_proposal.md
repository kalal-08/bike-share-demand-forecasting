# Full Stage 3 execution proposal — NOT AUTHORIZED

Measured all-100-ID, 24-hour expansion: 4,800 origin rows and 115,200 leads,
34.23 seconds end to end, 538,574,848-byte peak aggregate RSS and
7,111,420-byte peak new disk. Native lead/baseline construction took 23.679s;
publication 2.718s; all cache checks passed with zero extra source rows.
These measurements prove the daily width, not monthly-width spill sufficiency.

## Recommended complete scope

Preserve the approved frozen 100 IDs, feature policy, folds and source pins.
Materialize the full training/development interval [2024-10-01T04Z,
2026-05-01T04Z): 13,848 UTC hours, 2,769,600 directional origins and
66,470,400 lead rows before exclusions. Calibration/test schedules remain frozen
metadata; their outcomes/metrics stay withheld for Stage 4. This does not reduce
the approved 24-month source collection or change the evaluation contract.

Use 577 sequential 24-hour UTC partitions, exactly the demonstrated width.
No parallel workers, CSV/ZIP parsing or source rebuilds. Reuse immutable input
objects and authenticated hash proofs. Retain scoped inputs/checkpoints and
per-partition outputs once; build one version-pinned logical collection rather
than concatenating/copying the entire lead dataset. Aggregate metrics from
sufficient statistics, with exact fold/direction/lead/exclusion reconciliation.

## Proposed one full-stage grant

- Runtime: 28,800 seconds (8 hours), including controller tests, authentication,
  processing, exact reconciliation, publication/cache checks and recovery.
- Aggregate RSS: 2 GiB; DuckDB memory 512,000,000 bytes, spill 1 GiB.
- New total full-stage disk: 8 GiB, including all partitions, scratch and failures.
- Free disk: at least 10 GiB; available RAM 1 GiB before / 512 MiB during.
- Cumulative authentication: 32 GiB.
- Physical source-row reservations: 2,100,000,000. The conservative existing
  model reserves the full 3,504,000-row source panel once per daily projection:
  nominal 2,021,808,000. These are upper-bound reservations, not actual decoded
  row counts. Native pruning and source/scoped caching remain mandatory.
- Source-file byte reservations: 8 GiB (nominal 7,467,777,494 bytes).
- Scheduled origin rows: 2,769,600; candidate lead rows: 66,470,400.
- Declared derived-work reservations: 2,200,000,000, including aggregation and
  accepted-reader checks; retain the documented logical-work convention.
- One initial source projection per partition; recovery uses authenticated
  retained scoped inputs. Failed reservations remain charged without refunds.

The measured 34.226239-second expansion multiplied by 577 is 5.49 hours.
Plan approximately 5.5–7 hours with low confidence, not 4–5 hours. The 8-hour
ceiling leaves about 2.5 hours beyond the linear estimate, but only 1 hour beyond
the upper planning estimate. This is not guaranteed sufficiency. Daily measured
storage extrapolates near 4.1 GB; retain the provisional 8-GiB ceiling.

## Contract, clock and evaluation boundary

Use a distinct AUTHENTIC_STAGE3 contract in full_stage_contract.json, not the
pilot-only contract/hash with a larger schedule. Bind all 100 frozen IDs, the
full development range, fixed folds, source/cohort vintages and executed revision.
The associated full_stage_limits.json is PROPOSED_NOT_AUTHORIZED.

The immutable authorization created_epoch starts the single 28,800-second clock
immediately before controller implementation/tests begin. Implementation/tests,
authentication, processing, final acceptance and recovery all consume it; no
clock reset when the first authentic partition starts. Preserve failed charges.

Validation targets with target_end after 2026-05-01T04Z are WITHHELD_WINDOW,
remain scheduled and receive NULL labels. Exclude them from reported validation
metrics and reconcile counts by reason. Keep targets ending exactly at that
boundary eligible when all other checks pass. Add the exact boundary regression
before launch; the production rule already exists. Do not inspect calibration
or final-test outcomes to select policies.

## Reuse and duplication assessment

No Stage 1 or Stage 2 rebuild is required by the current evidence. Both accepted
stages remain inputs. Stage 3's full development materialization is unfinished
work, not redoing raw ingestion or hourly aggregation.

The two Stage 3 experiments intentionally overlap: the all-ID expansion includes
one day of the single-ID pilot. Each made one separately authorized Parquet
projection; both cache checks consumed zero additional source rows. Therefore do
not claim that no overlapping computation ever occurred. There is no evidence of
an accidental duplicate worker or duplicate admitted source month.

Keep accepted pilot outputs as evidence. Admit any prior output into the full
collection only with exact source, code, scope, schedule and semantic compatibility
proof. The pilot-only hashes and hourly boundary alignment differ from the full
contract, so do not blindly relabel them as full-stage partitions. Prefer shared
source proofs/caches and tested functions over a costly compatibility bridge to
save a few seconds. Never copy the full historical collection per partition.

Focus speed work on the measured lead-building phase (23.679s of the 34.23s
expansion). One candidate is computing known calendar values once per distinct
target hour and joining them, rather than repeated timezone conversions. This is
an unverified optimization: adopt only after a bounded synthetic equivalence/
timing check, including DST; preserve accepted code lineage and do not rerun
successful authentic pilots merely to benchmark it. No open-ended optimization.

## Mandatory implementation preflight

Before authentic full execution, implement and test a small sequential controller
with durable aggregate/per-partition accounting, fixed partition membership,
exclusive ownership, crash recovery and exact collection acceptance. The existing
single-partition guard alone is insufficient to enforce a shared global grant.
Resource monitoring must not recursively census every historical partition every
100 ms: maintain authenticated retained-size accounting and monitor only active
owned scratch, with bounded reconciliations between partitions. This preserves
limits and avoids the previous growing-census CPU problem.

Freeze the executed controller/core revisions before launch. Never allocate the
full global grant independently to each partition, reset counters, silently
retry source projections or automatically increase limits. Test refusal against
both remaining global and partition bounds, unknown/live locks, interrupted
publication, duplicate/overlapping partition membership and unchanged cache hits.
If the demonstrated invariants or resource preflight fail, preserve evidence and
stop before authentic processing rather than weaken requirements.

## Final acceptance and stop

Authenticate all 577 accepted members; prove unique complete scheduled origin/
lead membership, full declared scope, mature fit-label selection, unaltered cohort,
source masks/NULLs, exact per-direction/fold/lead sufficient statistics and matched
baseline populations. Report eligibility separately from scheduling and do not
require positive counts or an accuracy improvement. Preserve the pending two-
origin human review; automated checking cannot mark it owner-approved.

Full Stage 3 PASS requires every canonical Section H gate, including that review.
Update verdict, status/handoff and verification records. Stop before Stage 4.
No downloads, dependencies, PostgreSQL, cleanup, Git mutations or model fitting.
