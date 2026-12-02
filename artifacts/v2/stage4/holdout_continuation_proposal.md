# Stage 4 holdout continuation proposal

Execution status: HISTORICAL_CLOSED. Stage 4 is PASS_RESEARCH_SCOPE; see completion_report.md and stage4_verdict.json. Original proposed/approved details below are preserved as history and grant no new authority.

Status: OWNER_APPROVED_EXECUTING. The linked authorization is recorded in data/v2/stage4/recovery_20261104_v1/continuation_20261105_v1/authorization.json. Preflight observations below describe the historical prelaunch checkpoint.

## Verified metadata preflight

Branch stage/0-admission; HEAD f8b86c7141642e7b3f51451bd76b1e5b291ab07b. No Python worker was observed. Recovery records 577 development partitions, frozen validation selection and final predictors. Holdout has no completed files. Preserve the stale lock and pending failure receipt.

Existing Stage 2 authentication entries match hash descriptors and file metadata for 4,164,310,327 bytes. Fifteen remaining descriptors represent 802,391,121 bytes requiring authentication. Metadata matching is reuse eligibility, not fresh content hashing. Revalidate metadata before use and preserve the original proof chain.

Remaining 153 daily holdout partitions (61 calibration, 92 test) reserve 536,112,000 source rows and 17,625,600 predictions under the current implementation. Materialization reserves 423,014,400 derived rows; calibration input/group scans reserve 344,332,800. Scoring, test interval application and acceptance add further charged work; preflight must account for every operator. Existing recovery directory: 376,085,852 bytes at inspection.

## Requested linked grant

Authorize 28,800 additional execution seconds, starting when the versioned grant is recorded, including scoped fixes/tests, authentication, processing, evaluation, acceptance and authorized cleanup. Add 8,589,934,592 authentication bytes to the existing ceiling of 22,383,318,545: proposed cumulative ceiling 30,973,253,137 bytes. Preserve every prior reservation and failure. Do not reset counters or overwrite the expired grant.

All existing physical and processing ceilings remain unchanged: 2 GiB aggregate RSS, 8 GiB recovery workspace, 20 GiB combined owned disk, 10 GiB free reserve, launch/runtime RAM reserves and native memory/spill bounds. No additional fits or source allowances are requested. Revalidate exact inherited limits before execution.

## Ordered execution

1. Preserve original authorization/accounting/code lineage and dead-worker lock evidence. Implement only the linked-authority recovery adapter and required focused tests. Reuse completed development, selection and models without refitting.
2. Authenticate missing inputs using existing cache semantics; complete one calibration partition and checkpoint. Measure phase cost and disk coexistence. Continue only while remaining projected work fits the grant; ceilings are not proven sufficiency.
3. Finish calibration in sequential groups of at most seven days; verify all 48 support/quantile gates and freeze calibration.
4. Freeze test intent; complete test in sequential groups of at most seven days with immutable per-partition recovery.
5. Verify exact reconciliation, scheduled coverage, leakage, matched baseline metrics, interval diagnostics and normal accepted-reader/cache behavior. Publish only after canonical gates pass.
6. Perform only explicitly authorized dependency-checked cleanup after acceptance. Preserve proof anchors and failure/accounting history. Update verdict, status and handoff.

Runtime and full-scale retained/peak disk remain unmeasured. The first partition supplies evidence; no claim of a mathematical minimum or guaranteed completion is made. No downloads, dependency changes, Git mutations, PostgreSQL writes or Stage 5.
