# Stage 0 approved timestamp execution

Date: 2026-10-20. Decision: **CONDITIONAL PASS**, not full PASS. Stage 1 authorization: **not granted**. Branch `stage/0-admission`, HEAD `f8b86c7`; changes remain local and uncommitted.

## Accepted decision and evidence

The owner approved ADR-0006 and `NY_WALL_PROVISIONAL_V1`. Basis is `OWNER_APPROVED_PROVISIONAL`, provider_timezone_verified=false. The canonical master plan remains the only roadmap. Authentic March 2026/November 2025 evidence and historical supporting research are retained; no official timezone confirmation is claimed. See `timestamp_comparison_evidence.json`, `dst_range_probe.json` and ADR-0006.

| Check | Observed result |
|---|---|
| Input | Existing November early-member sample, 5,000 trips, SHA-256 b3eadddbc7712fd3ebd8b57b0e3df5f70716258cd3aa136691c25f3eafcf8b62 |
| UTC conversion | 9,976 unambiguous endpoint fields converted |
| Ambiguity | 24 endpoint fields quarantined, zero assigned offsets; 0.24% of 10,000 sampled fields only |
| Candidate loss | 46 station/direction/hour keys, eight within the provisional cohort; both UTC hours retained as incomplete |
| Trip eligibility | 14 trips fail timestamp/endpoint replay eligibility; no replay executed |
| Physical grid | 336 UTC hours x 20 stations x two directions = 13,440 buckets |
| Completeness | Zero COMPLETE buckets; all counts NULL because the source sample is partial |
| Origin/seasonal probe | 960 attempts at 2025-11-10T04:00Z, horizons 1..24; zero eligible forecasts, evaluation denominator zero, no metric |
| Columnar reconciliation | 5,000 canonical rows and 13,440 masked grid rows reconcile through Parquet/DuckDB |
| Resources | Final run 0.9546539 seconds excluding imports, 166,903,808 bytes end RSS (not peak), 397,746 bytes private output |
| Disk | Final free disk 138,228,170,752 bytes; reserve 10 GiB maintained |
| Limits | 340,001 / 500,000 parsed rows reserved; source reservation unchanged at 775,016,724 / 2,147,483,648 bytes |
| Validation | 26 focused Stage 0 tests passed; full suite 39 passed |

Raw strings, archive URL, member, sample hash and source row number are preserved in ignored private Parquet. Candidate instants are audit-only; ambiguous canonical UTC values stay NULL. Missing/unbounded endpoint uncertainty propagates into masks, features and evaluation. Tests exercise 23/25-hour physical grids, normal spring skip, malformed/nonexistent time partition taint, missing station directional loss and future-value independence of the seasonal fixture. Source month remains provenance, not a completeness guarantee.

The initial spike evidence was preserved with `-initial` suffixes before adding an explicit ambiguous-local-DST flag to the private grid and revalidating. Both 5,000-row reads consume the parse budget. No new raw bytes were downloaded. Historical blocked probes and proposal/review evidence remain history, not current verdicts.

## Remaining condition and next approval

The positive eligible real-source seasonal baseline remains **NOT_VERIFIED**: no sample establishes complete station-hour history or labels. Returning NULL and excluding evaluation is correct, but is not a successful real-demand forecast. Synthetic complete-history tests cannot close that gate. Full PASS is therefore not justified; no unrelated acceptance criterion was weakened.

Request owner direction for complete-coverage Stage 0 baseline proof. A verified cached April archive exists, but enough complete history may require a specifically revised row budget; alternatively use independently verified complete station-hour input with lineage. Do not silently raise the current ceiling or present V1 aggregates as newly verified V2 observations. Stage 1 still requires separate approval.

Provider confirmation remains a follow-up. Exhaustive source integrity, full-history cohort adequacy, full-member resource proof, actual Linux execution and hosting/public-artifact rights remain their approved later-stage gates. No model, deployment, operational saving or full-window adequacy claim is made.

## Files changed in this approval execution

- Source/test: `scripts/stage0_followup.py`, `tests/test_stage0_followup.py`.
- Contracts: `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`, `docs/PHASE2_CONTRACT_AMENDMENTS.md`, `docs/adr/0005-stage0-admission-corrections.md`, new `docs/adr/0006-provisional-new-york-timestamps.md`.
- Current state: `docs/PROJECT_STATUS.md`, `docs/HANDOFF.md`, `docs/VERIFICATION_LOG.md`.
- Evidence: this report, `approved_timestamp_spike.json`, `approved_timestamp_spike-initial.json`, `approved_validation.json`, `stage0_verdict.json`, `feasibility_spike.json`, `dst_raw_sample_audit.md`, `parse_budget.json`, `artifact_hashes.json`, and the historical proposal's acceptance/supersession notice in `timestamp_contract_proposal.md`.
- Private ignored output: final and preserved initial `approved_timestamp_rows*.parquet` and `approved_station_hours*.parquet`; no raw data added to Git.

Earlier uncommitted source/evidence files were preserved. V1 source/SQL/requirements/CI/original tests were not changed. No files were deleted, no dependency was installed, and no Git staging/commit/push/merge or Stage 1 action occurred. Exact commands and observed test outcomes are in `docs/VERIFICATION_LOG.md` and `approved_validation.json`.
