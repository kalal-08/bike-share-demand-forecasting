# Final Stage 0 verification — execution record

## Authorization and preflight

On 2026-10-20 the owner submitted the generated final-verification prompt and
instructed execution. This authorizes one corrected cached-April retry, minimal
attempt-specific code/tests and Stage 0 evidence updates. It does not approve
unresolved ADR choices, change scientific contracts, authorize downloads or
permit Stage 1. Changes remain unstaged and uncommitted.

Verified branch: `stage/0-admission`; HEAD:
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`. A pre-edit SHA-256 inventory covers
107 existing nonignored repository files. Existing work is preserved.

Preflight shared interfaces: the retry uses the same production timestamp helper,
snapshot scanner and authoritative parsed-row ledger. A new report and receipt
preserve the old failed evidence. The prior report's runtime and conservative
disk charge reduce the retry's remaining allowance. General limit remains
500,000; cumulative reservation starts at 678,001; check ceiling is 5,000,000.

Ruling: historical identity and archive partition evidence remain prerequisites
for full PASS, but their absence does not make the separately approved ADR-0008
snapshot experiment meaningless. Proceed with the bounded snapshot question;
retain production NULLs and do not claim calendar completeness. The cost of an
incorrect scope interpretation would be unjustified production admission, which
is explicitly prohibited by both the code and final verdict.

## Preparation and validation

The new synthetic retry test first failed with argparse exit 2 because no retry
entry point existed. The minimal patch adds a mutually exclusive explicit retry
flag, new fixed report/receipt paths and carried-forward runtime/disk accounting.
The test verifies preserved old evidence, cumulative reservations, reduced limits
and refusal of another invocation. No production-target or timestamp helper was
changed. No source rows were read during synthetic tests.

- `.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short`
  — 78 passed in 3.79 seconds, exit 0.
- `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`
  — 91 passed in 7.30 seconds, exit 0.

## Single real-source attempt

Authorized command:
`.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot --execute-approved-cached-april-retry`

Source: existing pinned April ZIP, four expected members, station `5276.04`, both
directions, April 15–21 daily origins at 04:00Z within April 8–22. No replacement
station, origin, source or second retry is permitted.

Runtime allowance: 1,800 minus the prior 70.61660109995864 seconds. Aggregate RSS
limit is 2 GiB; cumulative additional disk is at most 2 GiB including retained
failed outputs; free disk must remain at least 10 GiB. All parsed rows and unused
pre-reserved batches are charged. Hashing and source parsing share the watchdog.
Metadata investigation is separate, bounded, read-only official-source work.

Attempt outcome: **BLOCKED**, exit 1. Run `snapshot_retry-20261020T154203`
parsed 1,226,093 unique rows. Member 1 reached EOF and matched its 188,712,300-byte
size, SHA-256 and CRC; the remaining three did not complete. Windows denied
atomic replacement of authoritative `parse_budget.json` during member 2. The
scanner returned incomplete coverage without decoding another batch. No
automatic source retry occurred.

Observed retry resources: 458.4323 seconds, peak aggregate RSS 75,612,160 bytes,
new scratch/output peak 143,279,757 bytes and minimum free disk 135,786,799,104
bytes. Including the first attempt, processing time is 529.0489 seconds and the
conservative cumulative disk bound is 177,235,458 bytes. No hard ceiling was
breached. These are interrupted-path measurements, not full-month throughput.

The runtime source report retains its original 1,905,001 durable reservations.
The failed candidate requested 1,906,001 and decoded no new rows. Preserve its
exact bytes under `snapshot_retry_failed_reservation_candidate.json` and charge
the extra 1,000 conservatively at closure; authoritative budget and closed retry
receipt now agree on 1,906,001. Of this task's 1,228,000 added reservations,
1,226,093 were actually parsed and 1,907 are unused or failed batch debt.
The general 500,000 ceiling is unchanged; 3,093,999 below the closed exception
is not permission. Moving the failed pending file retained its SHA-256 exactly.

No observed duplicate, conflict, malformed row or missing ride ID occurred in
the examined prefix. Unassigned endpoints were 536 departures and 589 arrivals,
each over 1,226,093 unique source endpoints. Those are partial-prefix statistics,
not full-month quality rates or evidence of unbiased station activity. Raw-ID
groups are not historical validity certifications.

## Origin outcomes

Every entry below is for raw source ID `5276.04` under `SOURCE_SNAPSHOT_ONLY`.
Each direction requires 24 history and 24 target buckets. The incomplete scan
withholds all counts, so every candidate has the following exact exclusions:

| Origin UTC | Departure history | Arrival history | Departure targets | Arrival targets | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| 2026-04-15 04:00Z | 24 | 24 | 24 | 24 | Rejected: incomplete snapshot |
| 2026-04-16 04:00Z | 24 | 24 | 24 | 24 | Rejected: incomplete snapshot |
| 2026-04-17 04:00Z | 24 | 24 | 24 | 24 | Rejected: incomplete snapshot |
| 2026-04-18 04:00Z | 24 | 24 | 24 | 24 | Rejected: incomplete snapshot |
| 2026-04-19 04:00Z | 24 | 24 | 24 | 24 | Rejected: incomplete snapshot |
| 2026-04-20 04:00Z | 24 | 24 | 24 | 24 | Rejected: incomplete snapshot |
| 2026-04-21 04:00Z | 24 | 24 | 24 | 24 | Rejected: incomplete snapshot |

Exact lead/bucket masks are in `snapshot_retry_verification.json`; private grid
and withheld outputs remain ignored. Eligible origins: 0/7. Eligible diagnostic
prediction/label pairs: 0/336. Production evaluation was NOT_RUN; no production
denominator or admitted production pair was established.
Future-mutation proof is NOT_VERIFIED_NO_ELIGIBLE_ORIGIN, not a passing all-null
comparison. No forecast error, zero-demand, demand-bias or model-gain claim follows.

## Requirement-to-evidence matrix

| Stage 0 requirement | Current assessment | Evidence / limitation |
| --- | --- | --- |
| V1 history, code, metrics and tests preserved | PASS | 91 full-suite tests; protected paths unchanged in final hash comparison |
| Candidate-month enumeration | PASS | 24 listed candidates, October 2024–September 2026 |
| Representative schemas and integrity | PASS for examined scope | Existing manifests retained; new first-member EOF/hash/CRC; April as a whole incomplete |
| Accepted timestamp/DST policy | PASS for Stage 0 probe | ADR-0006/0007, authentic samples retained, focused synthetic safeguards; not provider confirmed |
| Independent endpoint/quality reconciliation | PASS for examined prefix only | 1,226,093 unique rows; directional categories reconcile; source remains incomplete |
| Training-only cohort feasibility | Retained bounded evidence | November sample yields 20 provisional candidates; full-history suitability remains later |
| Synthetic inventory and operational disclosure | Contract retained; remaining acceptance explicit | No observed inventory, unmet demand or real ROI claim; R2 decision register not inferred approved |
| Resource feasibility | PASS only for interrupted bounded path | No ceiling breach; monthly/backfill adequacy remains unverified |
| Artifact rights and zero-cost plan | Existing assessment retained; owner/release gates open | Raw data private; no publication, account, tile or paid-service approval fabricated |
| Access-policy compliance | No violation observed in scoped work | Cached source plus bounded official metadata; no archive download or access bypass |
| Complete April snapshot | BLOCKED | One of four members verified; authoritative budget replacement denied |
| Positive all-lead/both-direction snapshot baseline | BLOCKED | 0/7 origins; no admitted prediction/label pairs |
| Historical station validity | NOT_VERIFIED | Bounded official metadata review found no qualifying evidence |
| Contributing-source/calendar coverage | NOT_VERIFIED | No established archive assignment/cross-month coverage contract |
| Positive production-target baseline | BLOCKED | Identity, coverage and complete labels unavailable |
| Required owner choices | NOT_VERIFIED | Exact ADR-0001–0004 acceptance remains to reconcile |

Full PASS is unsupported. CONDITIONAL_PASS is also unsupported because ADR-0008
requires a complete positive snapshot plus applicable owner decisions. Final
verdict is BLOCKED. Stage 1 admission requirements are not satisfied and execution
authorization remains NOT_GRANTED.

## Smallest next approval

Authorize synthetic-only investigation of the authoritative-budget Windows
replacement failure and a reliable durable-accounting proposal before another
source run. The observed denial mechanism is known, but the specific external
holder/cause is not; do not label antivirus, Codex or another process as proven.
This request authorizes no new real-source processing. Separately obtain authentic
time-valid station/partition evidence and explicit remaining decision acceptance.
Do not assume another full restart fits the remaining row allowance.

## Final scope and consistency checks

Final checks parsed all Stage 0 JSON, reconciled the authoritative budget/closed
receipt/preserved candidate, verified every origin mask and confirmed nine stages
and the BLOCKED/no-Stage-1 verdict. Runtime source report and original failure
reports remain byte-identical; prior verdict backup preserves every JSON value.
Executable/test hashes match the tested runtime, and the first failed private
ledger hash is unchanged. Private ledger/detail artifacts are ignored by Git.

Against the 107-file pre-edit inventory, 13 existing files changed, seven were
created, 94 stayed unchanged and none were removed. Only the authorized diagnostic
entry point, its test and necessary Stage 0 instructions/docs/evidence changed.
The failed pending candidate was archived without changing its bytes. V1 source,
original tests, SQL, dependencies, CI, metrics, source-byte budget and historical
April/November evidence stayed unchanged. Exact paths are in
`final_verification_validation.json`. Whitespace checks passed with existing
line-ending normalization warnings only. Index empty; branch/HEAD unchanged;
no Python worker or unresolved pending file remains.

## Independent review and metadata findings

A separate read-only reviewer examined the scoped retry delta in
`scripts/stage0_snapshot.py` and its synthetic test, including cumulative row,
time/disk accounting and preservation/refusal behavior. No Critical or Important
finding was identified. The reviewer did not inspect live ledgers, execute tests,
validate source data or judge final resource compliance. Existing dirty-tree
changes were outside that review, not silently accepted as new work.

The bounded official-source investigation is recorded in
`final_metadata_review.md`. Historical station validity and contributing-archive
semantics remain NOT_VERIFIED. Official multi-member aggregation instructions
do not specify archive inclusion boundaries. Current GBFS and historical
inspections ending in March 2020 do not certify station `5276.04` for April 2026.
These are bounded evidence gaps, not a finding of source corruption.

Owner acceptance of the remaining ADR-0001–0004 choices is not inferred from
permission to execute this check. Linux execution, exhaustive 24-month integrity,
full-history cohort adequacy and hosting/tile account access retain their approved
later-stage gates. All 13 named Stage 0 evidence files exist; inventory enumerates
24 candidates from October 2024 through September 2026. Presence/listing is not
integrity or scientific approval.
