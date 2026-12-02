# Fresh April source verification

Date: 2026-10-21. Scope: one owner-approved original cached April stream, not a new month or backfill.

## Authority and accounting

- New grant: `fresh_verification_authorization.json`.
- Additional reservation ceiling: 3,864,000; cumulative Stage 1 ceiling: 7,728,000.
- Prior reservations: 3,864,000. The interrupted recovery copied this debt; it did not decode another archive.
- Prior cumulative charged/reserved clock: 2,013.6988183999201 seconds; unchanged ceiling: 3,600 seconds. Remaining at launch: 1,586.30118160008 seconds.
- Original failed and interrupted receipts, closure, source registry and executed transformation backups remain immutable. Stage 0 counters are separate and closed.
- One attempt; no automatic retry, downloads, other months, training, PostgreSQL writes, dependency changes or Git mutations.

## Preflight

Immediately before launch: available RAM 11,878,293,504 bytes; free disk 130,792,677,376 bytes. Existing Stage 1 private data: 2,183,204,516 bytes. Candidate copy: 939,987,350 bytes. Projected use including the existing 1,000,000,000-byte DuckDB spill ceiling: 4,123,191,866 bytes, below 4 GiB but with limited margin. No competing Python worker was observed; the two listed Python processes belonged to the preflight launcher/interpreter itself.

The existing watchdog enforces aggregate process-tree RSS, all old/new Stage 1 files, free disk, available RAM and the remaining cumulative clock. It terminates rather than increasing limits. A killed worker's durable reservation debt and interruption upper bound remain authoritative.

## Verification method

Reuse the existing pinned ZIP/CSV reader, canonicalizer, transformation recipe check, bounded output verifier and private candidate cache check. Fresh rows are canonicalized and compared in typed Arrow batches against every retained staging field, including raw JSON, provenance and UTC values. All members must reach CRC/SHA/byte-verified EOF. Duplicate outcomes are independently derived from authenticated rows; every canonical/quarantined, occurrence and directional-quality output value must reconcile. No unpinned Stage 0 SQLite ledger is used as provenance authority.

Only byte-identical verified candidate Parquet copies may enter the new namespace. The manifest stays private until an authenticated zero-reparse cache check succeeds. Consumers require both the accepted manifest hash and COMPLETE accounting. Production eligibility remains NULL, replay eligibility FALSE, historical identity/calendar coverage NOT_VERIFIED and timestamps OWNER_APPROVED_PROVISIONAL.

## Offline validation before launch

- Baseline: `.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short`: 63 passed in 31.10s.
- New tests initially failed because the new module did not exist. Fixture setup was corrected before accepting the expected RED result.
- New focused cases: `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_source_verification.py -q -p no:cacheprovider --tb=short`: latest 10 passed in 13.93s. Covers all four members, independent unknown endpoints, exact/conflicting/missing ride IDs, source/typed/quality/receipt/budget/clock corruption, cache refusal and real abrupt child exit before publication.
- Broad run before the final row-progress bookkeeping change: V2 73 passed in 45.32s. The final bookkeeping change was rechecked by the 10 focused tests.
- Prior regressions: `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short`: 113 passed in 10.77s.
- Bare V1-environment full collection failed because DuckDB is not installed there; no dependency was installed. Split runs are not a claim that one environment ran every test.
- Independent read-only pre-run review found no Critical/Important issue. The later bookkeeping-only review could not complete because the reviewer reached its usage limit; the changes were locally reviewed and covered by the focused tests. No private data was read by the reviewer.
- `git diff --check`: passed; existing LF/CRLF warnings only.

## Execution

Command: `.venv-v2/Scripts/python.exe -B -m src.v2.data.source_verify --execute-approved-april-stream`.

Session: 53618, terminal exit 0. `fresh_verification_result.json` records FRESH_SOURCE_INITIAL_BATCH_PASS. All four members passed verified EOF, 3,860,371 fresh rows matched every retained canonical field, duplicate/outcome and endpoint values reconciled, and the private zero-reparse cache check passed before accepted publication. The accepted manifest SHA-256 is `ce1429ddac38c9506e580fa8b0adbf464623d2ed7432518e59cc6ef55f5d5cb5`, authenticated by COMPLETE accounting. No second authentic parse or cache check was performed.

New reservations: 3,864,000; cumulative 7,728,000/7,728,000, without refunds. Canonical rides: 3,860,371; exact/conflicting duplicates, missing ride IDs and quarantines: zero. Endpoint-ledger records: 7,720,742. Missing assignments: departures 1,939 (0.0502283%); arrivals 10,498 (0.271943%). All other station IDs remain historically unverified. Nonempty raw IDs are not production validity proof.

This attempt used 863.5460578999482 seconds including startup headroom. Cumulative accounting is 2,877.2418560999213/3,600 seconds. Peak process-tree RSS: 1,951,174,656 bytes; aggregate Stage 1 disk: 3,123,204,864 bytes; minimum free disk: 129,840,607,232 bytes; minimum available RAM: 10,332,790,784 bytes. All unchanged hard limits held.

Fresh post-run V2 regression: the same `tests/v2` command passed 73 tests in 43.87s. The prior 113-test regression run remains applicable because no V1/Stage 0 runtime file changed. These are 186 distinct tests across the two compatible existing environments, not a single-environment full-suite claim.

Stage 0 stays CONDITIONAL_PASS. Stage 1 is IN_PROGRESS — INITIAL BATCH PASS, not full PASS. Historical station validity, calendar-window coverage, positive production-target proof and remaining historical ingestion are not established here. Stop after handoff; remaining clock does not authorize another source operation. Old failures and counters are preserved.
