# Cached-April Stage 0 verification: early stop

Decision: **BLOCKED** for the approved bounded verification. Date: 2026-10-20. Branch `stage/0-admission`, HEAD `f8b86c7`. Changes remain unstaged and uncommitted. Stage 1 is not authorized.

## Executed scope and finding

The owner fixed station `5276.04`, both directions, and daily origins April 15-21, 2026 at 04:00Z. The verification examined exactly the first 100,000 retained April sample rows, not the full monthly archive. The sample SHA-256 matched existing provenance: `780fb4605072a938d4ceabffad93ea629530f22d91839cf95cdc7557096adc43`, from `202604-citibike-tripdata-part1.csv`. Existing ZIP SHA-256: `fefc1fca369818baeb9206792e02a098b71b59f263064b6627b42317965e2ffb`; it was not recomputed by this precheck.

There are 46 missing start-station fields and 17 missing end-station fields in the examined rows. Under the accepted contract, an unknown station taints the potentially affected cohort bucket in its own direction. It cannot silently be classified as outside the cohort. Distinct affected required cells are counted once even if multiple witnesses affect the same cell.

| Origin UTC | Uncertain required history cells / 48 | Uncertain required target cells / 48 | Result |
|---|---:|---:|---|
| 2026-04-15 04:00 | 5 | 7 | Disqualified |
| 2026-04-16 04:00 | 1 | 0 | Disqualified |
| 2026-04-17 04:00 | 1 | 0 | Disqualified |
| 2026-04-18 04:00 | 9 | 0 | Disqualified |
| 2026-04-19 04:00 | 2 | 0 | Disqualified |
| 2026-04-20 04:00 | 6 | 0 | Disqualified |
| 2026-04-21 04:00 | 6 | 0 | Disqualified |

All 37 affected cells (30 history, seven targets) have reason `MISSING_STATION_ENDPOINT`. Counts are rejection witnesses, not exhaustive missingness totals. Zero target witnesses for a later origin do not mean its future labels exist or are complete. The exact affected leads by direction and role are in `april_precheck.json`.

Every candidate fails the required full 24-lead, two-direction trajectory. Therefore the owner's stop condition fired. The ZIP was not opened, no members were scanned/extracted, no aggregation was declared source-complete, and no baseline prediction or metric was issued. The precheck does not infer complete counts from partial data, zero-fill unknown observations, resolve station identity by guesswork, or silently relax the accepted contract.

## Resources and validation

- Command: `.venv-v2/Scripts/python.exe -B -m scripts.stage0_followup --april-precheck`; exit 0, report status BLOCKED (successful execution of a negative verification, not gate PASS).
- Parsed rows: 100,000, durably reserved before parsing. Cumulative reservation 340,001 -> 440,001. The original 500,000-row ceiling remains active. The approved check-only 5,000,000-row exception was unnecessary and was not activated.
- Runtime: 0.6407125 seconds. Windows-native peak working set: 31,948,800 bytes, below 2 GiB. Free disk at the final processing check: 138,242,015,232 bytes, above the 10 GiB reserve. Probe evidence: 6,111 bytes; only small source/test/documentation/evidence changes, no bulk data output. A 30-minute watchdog and runtime/memory/pending-write guards were active.
- New tests were observed failing before implementation: three failures due to the missing rejection function. After implementation: three passed, 15 deselected.
- Focused Stage 0 regression: 29 passed in 1.53 seconds.
- Full suite: 42 passed in 4.37 seconds, including original V1 tests. Protected V1 paths and staged diff are unchanged.

No source downloads, training, dependency changes, PostgreSQL writes, publication, Git mutations or Stage 1 execution occurred. Source byte reservations remain unchanged. Original source samples and all prior evidence remain preserved.

## Scope limits and handoff

Policy: `NY_WALL_PROVISIONAL_V1`; basis `OWNER_APPROVED_PROVISIONAL`; provider_timezone_verified=false. Provider confirmation remains a follow-up, not the cause of this rejection. Source completeness and cross-archive partition coverage remain NOT_VERIFIED because the full scan was correctly skipped.

Earlier timestamp conversion, ambiguity quarantine and columnar evidence remains valid historical safety evidence. It does not supply a positive eligible forecast. Exhaustive multi-month integrity, full-history cohort adequacy and later-stage gates are unchanged.

Stop for owner direction. Do not automatically choose other origins/stations, open the archive, broaden acquisition, change the conservative uncertainty contract or reuse the unused exception for another task. This result applies to the seven approved April candidates; it is not proof that every possible window is infeasible.

Files changed in this execution: `scripts/stage0_followup.py`, `tests/test_stage0_followup.py`; new `april_precheck.json` and this report; updated `parse_budget.json`, `stage0_verdict.json`, `feasibility_spike.json`, `dst_raw_sample_audit.md`, `artifact_hashes.json`, `docs/PROJECT_STATUS.md`, `docs/HANDOFF.md`, `docs/VERIFICATION_LOG.md`. No source archive, V1 application file, dependency, SQL or CI workflow was modified.
