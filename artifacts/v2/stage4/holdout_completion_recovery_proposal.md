# Stage 4 remaining holdout and acceptance recovery

Execution status: HISTORICAL_CLOSED. Stage 4 is PASS_RESEARCH_SCOPE; see completion_report.md and stage4_verdict.json. Original proposed/approved details below are preserved as history and grant no new authority.

Status: OWNER_APPROVED_EXECUTING under continuation_20261105_v2/authorization.json. The prior grant remains expired. The request and prelaunch observations below are preserved historically.

## Observed checkpoint

The original continuation authorization expired on 2026-11-05 at 19:20:33 IST. At the subsequent inspection, worker PID 8472 was absent and session 6961 returned exit code 1. The monitor's code-host generation had reset. No worker traceback or new resource-stop receipt is available; the exit cause is NOT_VERIFIED. Do not equate the connection failure with a proven worker failure cause.

All 61 calibration partitions and 48 calibration groups completed. Each group passed the approved support thresholds. Test materializations and exports have 69 complete descriptors, through September 7 at 04:00Z. No September 8 source intent exists. Metadata indicates a clean next-partition boundary; retained hashes and checkpoint scopes still require authentication on recovery.

Current accounting: 541,444,800 input-row reservations; 2,250,444,623 input bytes; 25,224,000 predictions; 2,328,475,594 derived rows; 23,470,344,555 authentication bytes; eight fits and 1,600,000 training samples. No counters were reset. The expired authorization and failed/pending evidence remain unchanged.

The last recorded worker checkpoint was 16,137.834 seconds into the grant. This is not proof of the worker's exact terminal time. The wall-clock authorization has expired regardless of the unused difference. Preserve measured work, elapsed authorization and unobserved downtime as distinct facts.

## One proposed linked grant

Approve **14,400 additional seconds**, starting when a new versioned authorization is recorded. This is a ceiling, not a demonstrated minimum or completion guarantee. It includes scoped recovery fixes/tests, authentication, the remaining test partitions, publication, scientific acceptance, authorized cleanup and handoff.

Suggested phase reservations within that single clock:

| Phase | Seconds |
| --- | ---: |
| Linked-authority/lock recovery fix, focused tests and launch | 600 |
| Authenticate reusable checkpoints | 1,200 |
| Remaining 23 test partitions | 3,600 |
| Candidate publication | 900 |
| Exact scientific acceptance, reports and accepted-reader checks | 3,600 |
| Authorized cleanup and handoff | 900 |
| Recovery headroom | 3,600 |
| Total | 14,400 |

The observed test rate between the first and 69th completed partitions was approximately 128.6 seconds per partition, suggesting about 49 minutes for the remaining 23 at that rate. Recovery, final publication and authentic acceptance costs remain estimates. The extra hour is explicit recovery headroom, avoiding a zero-margin three-hour ceiling.

Request **zero additional authentication or processing allowance**. Existing cumulative limits remain: 30,973,253,137 authentication bytes, 700 million input rows, 16 GiB input bytes, 3.5 billion derived reservations, 33,448,320 predictions, ten fits and two million training samples. The authentication allowance currently has 7,502,908,582 bytes remaining.

The remaining holdouts nominally require 80,592,000 input-row reservations, 297,675,706 input bytes, 2,649,600 predictions and 68,889,600 derived reservations. Nominal resulting totals are 622,036,800 input rows and 27,873,600 predictions. Scientific acceptance adds separately charged derived work, estimated below 350 million rows, within the existing ceiling. Do not infer allowance for a repeated source attempt from headroom.

Keep 2 GiB aggregate RSS, 8 GiB recovery workspace, 20 GiB combined owned disk, 10 GiB free reserve, 1 GiB/512 MiB launch/runtime RAM reserves and existing native memory/spill bounds unchanged. Measured metadata-only footprint: recovery 704,856,666 bytes; preserved prior workspace 12,869,667,179 bytes; combined 13,574,523,845 bytes. Free disk was 49,875,623,936 bytes. Recheck before launch.

The closed 28,800-second continuation plus proposed 14,400 seconds is 43,200 seconds of authorization across those two grants. Earlier Stage 4 grants remain separate, preserved historical authority. No refunds, backdating or resetting of any clock or reservation are permitted.

## Minimal scoped repairs and execution

1. Record the new authorization and immutable prior accounting snapshot, linked to continuation authorization SHA-256 `e1fc6c62f89d552869d2b15ae39ff476083ccaf749dc99714bb26f0dde655cd3` and the unchanged scientific producer authority. Support only the approved new clock; do not enlarge other limits.
2. Preserve every dead-worker lock in a unique name. The current adapter's fixed `prior_full_stage.lock.json` already exists; a second handoff must not overwrite it. Add focused regression coverage for linked authority, inherited charges and evidence-preserving lock recovery.
3. Preserve executed-code snapshots. Capture failures and stdout/stderr durably. Use a uniquely identified hidden background worker so observation-host loss does not silently remove the only terminal evidence. Confirm no live writer before launching.
4. Reuse completed materialization/scoring/export checkpoints and frozen calibration. Necessary cache/scope authentication is not permission to repeat source processing, model fits, prediction reservations or calibration selection. Stop on an incomplete unsupported checkpoint.
5. Complete only the remaining 23 partitions, then publish the candidate. Execute frozen acceptance revision v4, evaluating every canonical gate. No PASS from matching totals or synthetic results alone.
6. Cleanup only after genuine scientific acceptance, using the already approved exact-path dependency policy. Preserve required proof anchors, accepted stages, code lineage and all failure/accounting history. Zero deletion is valid if no path qualifies.

No downloads, dependencies, PostgreSQL writes, Git mutations or Stage 5. Stop at a genuine integrity, physical-resource or authorization boundary.
