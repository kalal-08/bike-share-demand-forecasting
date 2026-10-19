# Stage 0 handoff

STAGE: 0 | BASE_SHA: 89fa8ff7f5b5b2fe4e03be536cbbb890596a9772 | BRANCH: stage/0-admission

STATUS: BLOCKED. Stage 1 and modeling are not admitted.

SCOPE_EXECUTED: Applied all ten owner-approved corrections to the canonical master plan and Phase 2 amendment register. Enumerated 24 months, attempted bounded November downloads, verified a cached April ZIP and four CSV members, inspected 250,000 source rows, checked Windows dependencies, PostgreSQL read-only access, existing GitHub CI, resource slice behavior and artifact rights. No V1 application behavior was changed.

COMMANDS_AND_EXIT_CODES: `artifacts/v2/stage0/verification_commands.json`, `source_run.json`, `local_sample_run.json` and `docs/VERIFICATION_LOG.md`. A download timeout is retained as a failure, not PASS. No new CI or deployment was run.

DATA_EVIDENCE: `month_inventory.csv`, `source_schema_matrix.csv`, `zip_member_manifest.jsonl`, `source_sample_audit.json`. April cached ZIP SHA-256 fefc1fca369818baeb9206792e02a098b71b59f263064b6627b42317965e2ffb. Cached length matches official listing; provider checksum/remote byte identity remains NOT_VERIFIED. Raw/partial files and samples are ignored local files.

INVARIANTS_AND_TESTS: Original V1 regression suite retained. Stage 0 tests cover budget enforcement, ZIP safety, hypothetical DST, partial-vs-zero state, uncapped quantile and strict underway boundary. These are guard/contract tests, not completed Stage 1-6 implementations. Sample benchmark reconciles Pandas/Polars station counts and DuckDB/Parquet row count.

DECISIONS_OR_OWNER_APPROVALS: ADR-0005 records accepted corrections. Existing clean checkout used as expressly requested. Instantaneous transfers and synthetic stock remain explicit. Public pack rights and hosting account approval remain later gates.

FINAL REVIEW: A read-only reviewer found off-by-one parsing, missing cumulative row reservations, pending-write disk checks and cooperative-only deadline gaps. Corrected iterator, durable row reservations, projected disk checks and wall-clock watchdog added. Focused tests passed; the off-by-one regression was observed failing before the fix. Corrected stale transfer note and canonical-plan header. No second reviewer run was claimed.

RULINGS: Stop remote retries after timeout and retain their evidence; use cached source for limited parser proof. This leaves authentic DST/timezone proof blocked rather than weakening admission. Unreviewed source data is not committed. Reviewer declined to judge still-incomplete source/benchmark/spike evidence; final verdict explicitly marks those open rather than treating them as approvals.

NEXT_SINGLE_ACTION: Authenticate representative DST bytes and provider time convention, then resume blocked Stage 0 gates within remaining or owner-revised limits. No fallback 12-month window was selected; all 24 candidate months were listed, but integrity remains unverified outside the cached sample. A shorter window alone would not fix source timezone uncertainty.

NEXT_AGENT_READ: User instructions, canonical master Stage 0 and Section C, ADR-0005, PROJECT_STATUS, stage0_verdict.json, this HANDOFF. Do not restart Phase 3 research or begin Stage 1 automatically.

FILES_CHANGED: See the Stage 0 branch commit and `git show --stat`. Git history is the authoritative commit identifier; no placeholder commit SHA is fabricated here.
