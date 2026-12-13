# Stage 4 completion report

Status: **PASS_RESEARCH_SCOPE**. Closed 2026-11-06T01:37:00.403991+05:30. Stage 5 is not started.

## Acceptance evidence

- Development: 577 admitted partitions; eight full-stage fits with mature, unique training keys. The two earlier pilot fits remain separate history.
- Calibration: 61 daily partitions and 48 direction/lead groups. Minimum support: 143,092 pairs, 1,441 origins, 61 UTC dates and 100 recorded IDs.
- Frozen test: 92 daily partitions; 10,598,400 scheduled forecast cells and 10,543,200 evaluable cells. All 55,200 label exclusions are declared test-boundary withholding.
- Exact source/prediction/interval projections, 1-24 lead grids, origin cutoffs and frozen model/calibration lineage passed. Matching totals alone were not used for acceptance.
- Metrics, baseline comparison, run manifest, trajectory validation and test-split audit are bound to the accepted bundle. The normal bounded reader adds pinned model/data/cohort/feature hashes to each row.

## Held-out results

| Direction | MAE | Weekly baseline MAE | Interval coverage | Mean interval width | Matched cells |
| --- | ---: | ---: | ---: | ---: | ---: |
| Arrivals | 5.2274 | 5.6198 | 79.807% | 14.4752 | 5,271,600 |
| Departures | 5.2027 | 5.7437 | 79.892% | 14.4170 | 5,271,600 |

Errors and widths are recorded endpoint counts per individual hourly forecast cell, pooled across the 24 leads. Comparisons use identical eligible cells; these are not unique ride totals. The predictor was selected using validation only. No test-driven retuning occurred. Empirical coverage is close to the nominal 80%; it is not a distribution-free guarantee. Detailed per-lead, ID, training-volume, UTC-month and season diagnostics remain in metrics.json.

## Accounting and recovery

Final full-stage ledger: {"derived_rows": 2698095586, "hash_bytes": 24155929830, "input_bytes": 2548120329, "input_rows": 622036800, "model_fits": 8, "prediction_rows": 27873600, "training_rows": 1600000}.

The completion grant added exactly 80,592,000 source-row reservations and 2,649,600 predictions, representing the remaining 23 partitions. Additional fits: zero. Saved calibration and test work was authenticated and reused. Earlier grants, failures, reservations and executed-code snapshots remain unchanged.

Scientific acceptance took 73.02 minutes, including exact projection checks, grouped metrics, publication and reader verification. Worker-measured peak RSS: 920,813,568 bytes; peak combined owned disk: 13,720,665,559 bytes. Initial repeated filesystem/authentication checks contribute overhead. No claim is made that observation-host loss caused the earlier worker exit; that cause remains unverified.

## Cleanup and preservation

Cleanup review completed with zero eligible deletions and zero bytes freed. All 215 protected accepted paths remained unchanged; a post-review normal-reader batch passed with zero source reparse. The original 12,859,224,064-byte database and 9,044,354-byte WAL are explicit recovery proof anchors and were retained. No files were deleted merely because they looked old. The exact-path retention inventory is local under continuation_20261105_v2/retention_inventory.json.

V1, accepted Stages 1-3, raw archives, proof anchors, accounting and code lineage remain preserved. No downloads, dependency changes, PostgreSQL writes, Git mutations or Stage 5 execution occurred.

## Changed files

- src/v2/modeling/full_stage.py, holdout_continuation.py, acceptance.py and final_acceptance.py.
- tests/v2/test_stage4_holdout_continuation.py, test_stage4_acceptance.py and test_comparability.py.
- Existing Stage 4 verdict/proposals/evidence; PROJECT_STATUS.md, HANDOFF.md and VERIFICATION_LOG.md.
- New source-safe completion, recovery and cleanup reports under artifacts/v2/stage4/. Private grants, checkpoints and executed revisions stay under ignored data/v2/stage4/.

## Validation

Focused continuation tests: eight passed in 2.96 seconds. Acceptance tests: nine passed in 49.62 seconds, covering synthetic end-to-end acceptance, recovery, immutable reports, pooled metrics and an independently authorized reader. Earlier calibration/model/metric checks remain recorded; no broad passing suite or source processing was repeated for closure. Report-only provenance additions compiled and were inspected in authentic accepted outputs.

Authoritative accepted manifest: `data/v2/stage4/recovery_20261104_v1/accepted_research_v1/manifest.json`.
Closure receipt: `data/v2/stage4/recovery_20261104_v1/continuation_20261105_v2/execution_closure.json`.

## Scope limitations

- Snapshot-recorded ID research activity, not verified physical-station identity or calendar-total demand.
- New York wall-time semantics remain OWNER_APPROVED_PROVISIONAL, not provider verified.
- Serial/cross-station dependence limits interval guarantees; reported coverage is empirical.
- V1 metrics remain separate historical results; no unmatched V1 accuracy claim.
- Original interrupted-worker exit cause remains unverified; all failed charges and evidence retained.
