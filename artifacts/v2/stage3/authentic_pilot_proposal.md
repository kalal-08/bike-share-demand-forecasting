# Stage 3 consolidated policy and authentic-pilot proposal

Status: PROPOSED; no authentic processing is authorized or started.
Date: 2026-11-02. Existing Stage 0–2 allowances remain closed.

## One owner decision

Approve the exact contract in `proposed_contract.json` and the numeric ceilings
in `proposed_pilot_limits.json` for one fixed pilot, not full Stage 3 expansion.
Contract hash: `79fccc8350a63679dd0f26b1af45d686e9f91f30d91aa2818f4e8481794d5c71`.
The implementation authorization covers synthetic verification only. It does not
approve these scientific settings or permit real panel decoding/hashing.

## Scientific settings proposed for approval

- Use the accepted V3 `snapshot_recorded_endpoint_count` only when
  `research_eligible=true`; never substitute diagnostics or original NULL counts.
- Preserve all 100 frozen raw IDs. The pilot uses only `4395.07`, selected by
  lexicographic ID order from the pinned cohort, without inspecting outcomes.
- Origin-frozen lags: 1, 24 and 168 physical UTC hours. Strict rolling means:
  24 and 168 hours. Recent-average baseline: the preceding 24 eligible hourly
  buckets; any missing/uncertain consumed bucket makes that value unavailable.
  These are proposed feature choices, not a new cohort-selection policy.
- Four independent baselines: last completed hour, UTC-day, UTC-week and recent
  average. Baselines do not inherit unrelated feature-history exclusions.
- Proposed chronological origin blocks: training
  [2024-10-01T04Z,2026-02-01T05Z); validation
  [2026-02-01T05Z,2026-05-01T04Z); calibration
  [2026-05-01T04Z,2026-07-01T04Z); final test
  [2026-07-01T04Z,2026-10-01T04Z).
- Validation refits at February 1 05Z, March 1 05Z and April 1 04Z; each
  evaluates its following calendar month. Training labels must end by the
  relevant fit cutoff. Later validation observations may enter subsequent
  expanding fits, but calibration/test observations cannot.
- All reported out-of-sample origins are at/after the cohort cutoff
  2026-02-01T05Z. Calibration/test schedules are frozen metadata only; no interval
  calibration or final-test metrics are authorized in Stage 3.
- WAPE is a percentage of pooled absolute-error/actual sums; zero denominators
  are unavailable. RMSE pools squared-error sums. Native and common-baseline
  populations remain separate; later model comparisons need their own matched
  eligibility. Pooled lead summaries count forecast cells, not independent trips.

## Fixed pilot

Station `4395.07`, both directions, hourly origins from 2026-02-15T05Z through
exclusive 2026-02-17T05Z. This declares 48 timestamps, 96 directional origin rows
and 2,304 lead rows. Source history/labels span [2026-02-08T05Z,2026-02-18T04Z),
239 physical hours, at most 478 logical panel rows. Label access stays in validation.
Do not substitute another station/window after observing failures.

The pilot must produce at least one common eligible 24-lead trajectory for both
directions at the same source-ID/origin, including required features and all four
baselines. A zero actual-count sum is allowed and WAPE stays N/A; positive demand
or beating a baseline is not an acceptance requirement. If no origin qualifies,
retain exclusions and return BLOCKED rather than select a different sample.

## Proposed hard ceilings

| Counter/resource | Ceiling |
|---|---:|
| Total processing runtime, including authentication/publication/recovery | 1,800 seconds |
| Aggregate RSS, including children | 2 GiB |
| New pilot disk, including failures, cache and spill | 2 GiB |
| Free-disk reserve | 10 GiB |
| Available RAM before/during | 1 GiB / 512 MiB |
| Cumulative payload authentication | 6 GiB |
| Physical source-row reservations | 3,600,000 |
| Source-file byte reservations | 16 MiB |
| Scheduled directional origin rows | 96 |
| Candidate lead rows | 2,304 |
| Declared derived-work reservations | 200,000 |
| DuckDB memory/spill | 512,000,000 bytes / 1 GiB |
| Initial attempt | One; checkpoint recovery only within the same grant |

Charge the full 3,504,000-row panel and its 12,942,422 pinned bytes for the initial
source projection, even if predicate pruning reads less. Those are conservative
reservations, not measured physical decoder row visits. Persist the small scoped
input and its descriptor so authenticated recovery need not reread Stage 2.
Derived-work accounting reserves `12 * scoped_input_rows + 20 * candidate_lead_rows`,
plus publication and bounded-reader work; it is a declared logical-work model,
not a claim about optimizer-internal visits or actual hardware I/O.

The normal upstream reader binds 100 output pins totaling 4,966,634,059 bytes.
Reuse the authentic Stage 2 checkpoint only through its pinned closure/budget/
checkpoint chain and unchanged size/mtime/inode continuity. Charge any fresh
hashing to Stage 3 and label proof reuse honestly. The 6-GiB allowance includes
cold authentication if cached continuity is unavailable. No Stage 2 meter is
created and its accounting is never modified.

## Execution and recovery

Use the existing `Stage3Guard` and `execute_partition` production functions.
After approval, create a fresh immutable authorization in
`data/v2/stage3/pilot_20261102_v1/`, binding the approved contract, runtime and code
hashes; create no such authorization before approval. Copy the executed revision,
start one monitored worker, and persist accounting before expensive phases.

Record phase timings for prior proofs, input admission, scoped projection,
features, leads/baselines and verification/publication. Keep failed reservations.
Authenticate retained checkpoints; foreign/live locks block. Uncheckpointed input
or bulk output is not silently overwritten. Manifest-before-registry interruption
recovers only from a durable exact-verification anchor under exclusive ownership.

After technical acceptance, read features/leads through the normal bounded reader
and demonstrate cache reuse with zero additional source-row reservations. Produce
two review origins at February 15/16 05Z with exact histories, cutoffs, baseline
values and label/mask/split decisions for the canonical human review requirement.
Human review is not silently waived by automation.

Stop after pilot reporting. A pilot PASS is not full Stage 3 PASS. Propose a
measured full-stage grant and partition schedule afterward; do not expand.
No downloads, CSV/ZIP parsing, dependencies, cleanup, PostgreSQL, Git changes,
model fitting, calibration, deployment or Stage 4.

## Cost evidence and limits

Current evidence is synthetic only. Real authentication, decode/pruning, spill
and end-to-end runtime remain unmeasured. Planning range: roughly 5–20 minutes
for this small pilot, with a 30-minute ceiling; this is an estimate, not a promise.
The large cold upstream hash set may dominate the small native computation.
Do not extrapolate synthetic test runtime into a guaranteed full-stage estimate.
Peak planning must reserve the 1-GiB spill, a bounded native working set and
retained failed/candidate outputs simultaneously; no historical collection copy.
