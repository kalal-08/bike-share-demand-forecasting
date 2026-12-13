# ADR 0008: Source-snapshot diagnostics support conditional Stage 0 admission only

Status: Accepted by the owner on 2026-10-20, initially for documentation only. The later execution chronology is preserved below. Current Stage 0 outcome is CONDITIONAL_PASS after the separately authorized ADR-0009 memory-recovery scan verified all four members and seven positive snapshot origins. This is not full production PASS, proof of historical identity/calendar coverage or permission for Stage 1. Current evidence: `../../artifacts/v2/stage0/snapshot_memory_recovery_verification.json`, `admission_final_validation.json` and current PROJECT_STATUS/HANDOFF; earlier failed reports remain unchanged.

## Purpose and scope

Stage 0 distinguishes engineering feasibility from production-data eligibility. It may demonstrate a functioning, leakage-safe data path over one completely examined source snapshot while historical station validity or archive partition semantics remain unresolved. This explicitly reduces the evidence required for CONDITIONAL_PASS, not for full PASS; it does not resolve the missing metadata.

This exception applies only to Stage 0 feasibility evidence. The approved production forecasting target remains `KNOWN_ID_RECORDED_ENDPOINTS_V1`. The timestamp policy remains `NY_WALL_PROVISIONAL_V1`, labelled `OWNER_APPROVED_PROVISIONAL`, with provider_timezone_verified=false. The master plan remains canonical and Stages 0–8 remain unchanged.

## Two distinct completeness claims

`SOURCE_SNAPSHOT_COMPLETE` means every expected CSV member of a pinned archive has been examined to EOF, integrity checks have passed, and parsed rows, duplicates, conflicts, rejects and endpoint categories reconcile. Preserve archive/member hashes and row provenance. Unresolved conflicts or parsing losses that could affect the diagnostic target prevent its positive proof.

It does not establish `CALENDAR_WINDOW_COMPLETE`. Trips contributing endpoints within a calendar window may occur in other archives unless the source partition rule or equivalent coverage evidence establishes otherwise. Partial samples, filtered scans, HTTP success and member hashes alone cannot establish source-snapshot completeness. Report these two claims separately; do not reuse the production `source_complete` flag to disguise the distinction.

## Diagnostic identity and counts

The diagnostic may group endpoints by their original, nonempty source station-ID strings. These identifiers represent source-recorded identifiers, not independently verified historical station entities. Do not infer identities from names or coordinates, invent validity intervals, or provide synthetic evidence to bypass the existing validity guard. Record historical identity validity and station service state as `NOT_VERIFIED`. Preserve missing or unusable identifiers in the provenance-linked directional quality ledger.

Label diagnostic outputs `SOURCE_SNAPSHOT_ONLY`. They must not be reported as verified observations or evaluation labels for the approved production target. A zero may mean zero qualifying recorded endpoints in the fully examined snapshot. Where production source coverage or historical identity remains unverified, production counts remain NULL or ineligible. Preserve timestamp quarantine, invalid-record handling, uncertainty propagation and independent endpoint accounting. Unknown endpoints must never become synthetic external replay flows. The isolated `scripts/stage0_snapshot.py` diagnostic leaves the existing production-target probe and its fail-closed runners unchanged.

## Required positive diagnostic

Retain source station-ID string `5276.04`, both directions, and the seven predeclared daily origins April 15–21, 2026 at 04:00Z within the April 8–22 envelope. Do not substitute stations or origins after inspecting results. Use the existing cached April archive; this proposal requires no download.

Require at least one origin with all 24 leads in both directions: 48 diagnostic predictions and corresponding snapshot labels. For lead `h`, the UTC-week baseline reads only the historical bucket beginning at `origin + (h-1) hours - 168 hours`. Required historical and target buckets must be complete within the declared diagnostic population and free of unresolved target-affecting uncertainty. Report every rejected origin, exact reasons, prediction/label denominators and a future-label mutation check demonstrating unchanged predictions. No model fitting is required. Snapshot labels are not independently verified production labels or proof of operational forecast skill.

## Verdict and downstream gates

Approval of this amendment alone changes no verdict. After successful diagnostic verification, Stage 0 may receive `CONDITIONAL_PASS` only if all other applicable Stage 0 requirements and owner decisions are satisfied. List historical identity, archive partition semantics and production complete-window verification explicitly as unresolved conditions. Required approval of remaining ADR-0001..0004 choices is not inferred from this decision.

Full `PASS` continues to require the original positive, source-complete real-window baseline under the approved production target. Failed integrity, unreconciled records, exhausted resource limits or no qualifying diagnostic origin means `BLOCKED`, not conditional success. Preserve historical evidence and its original target scope; do not relabel earlier April rejections or synthetic fixtures as this diagnostic.

Resolve historical identity, contributing-source coverage and production-target eligibility before admitting affected data to Stage 3 forecasting/evaluation artifacts or Stage 4 modeling. Stage 1 integrity and Stage 2 identity/coverage checks retain their existing responsibilities. Diagnostic outputs cannot establish simulator eligibility, model accuracy, operational performance or a frozen cohort. Stage 1 work always requires separate owner authorization, even after a conditional verdict.

This supersedes only the clauses in ADR-0005/0006/0007 and master Section E that require independently time-valid identity, calendar-window coverage and a production-target positive baseline before considering CONDITIONAL_PASS. Those requirements remain for full PASS and downstream production admission. Production C2–C6 definitions, source integrity, timestamp safeguards, leakage, replay conservation, rights and resource limits are unchanged.

## Historical first execution and closed check-specific exception

The initial approval permitted documentation amendments only. The subsequent owner instruction to execute the generated prompt separately authorized minimal diagnostic implementation, synthetic tests and one cached-April experiment. No download, training, PostgreSQL write, dependency change, staging, commit, push, merge or Stage 1 was authorized. Changes remain unstaged and uncommitted.

That single experiment received a 5,000,000 cumulative parsed-row ceiling, including the prior 440,001 reservation. Hard limits were peak RSS <=2 GiB including processing children, additional disk <=2 GiB, runtime <=30 minutes across processing commands and free disk >=10 GiB. Charge rejected/non-cohort rows, rereads and failed batches; stop before exceeding a limit. No automatic retry or extension is allowed.

The experiment stopped after 237,000 parsed rows and 238,000 additional reservations, leaving 678,001 cumulative reserved rows. The final unused 1,000-row batch remains charged. No member EOF or positive origin passed. The exception is CLOSED_NO_RETRY; 4,321,999 rows below its ceiling are not permission for another attempt. The general limit stays 500,000, so its default parser now fails closed against the larger cumulative debt; this does not silently raise that limit. Source-byte budgets are unchanged. Preserve the failed run and request explicit approval for any separately identified retry using new evidence/receipt paths and the same cumulative accounting. See `snapshot_verification.json`, `snapshot_parse_exception.json` and `snapshot_validation.json` under `artifacts/v2/stage0/`.

## Separately authorized final retry and closure

The owner later submitted the final-verification prompt, explicitly authorizing
one corrected-code retry and attempt-specific naming. It retained the same
station, origins, 5,000,000 cumulative-row ceiling and original scientific gates.
The retry used new report/receipt paths, subtracted the original 70.6166 seconds
from the shared 30-minute processing allowance and charged retained failed-run
disk against the 2 GiB total. This is execution authority, not new acceptance of
ADR-0001–0004 choices or permission for Stage 1.

Run `snapshot_retry-20261020T154203` parsed 1,226,093 rows, verified one of four
members to EOF/hash/CRC, then stopped on WinError 5 replacing authoritative
`parse_budget.json`. No new batch was decoded after the failed replacement. The
exact denying process was not identified. The 458.4323-second retry had no resource
ceiling breach; combined observed processing time was 529.0489 seconds and the
conservative cumulative disk bound was 177,235,458 bytes.

Runtime reservations were 1,905,001. The failed pending 1,000-row candidate was
preserved as `snapshot_retry_failed_reservation_candidate.json` and conservatively
charged at closure, leaving 1,906,001. The runtime report remains unmodified;
`final_verification_validation.json` records the upward-only reconciliation.
The general limit stays 500,000. Both attempts are CLOSED_NO_RETRY; remaining
3,093,999 rows are not permission. No complete snapshot, eligible origin or
production baseline exists. Stage 0 remains BLOCKED; further source processing
requires a separately approved reliable accounting path and explicit experiment.
