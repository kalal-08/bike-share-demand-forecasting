# Cached May–June execution

Date: 2026-10-21. One bounded May batch, then one June batch automatically only if May passes. No other source month, download, training, dependency change, PostgreSQL write, Git mutation or Stage 2.

## Authority and preservation

The owner approved May, added June, then authorized completion within the recorded combined scope/budgets and automatic task-related defect correction. The executable grant is may_june_authorization.json; the earlier budget proposal remains historical. All closed April receipts and accepted files are pinned. The pre-change 169-file fingerprint and affected-file backups are local under data/v2/stage1/checkpoint-20261021-may-june/. No earlier failed receipt or accepted manifest is rewritten.

Reservations: 5,500,000 May and 6,500,000 June; 12,000,000 new and 19,728,000 including closed April debt. Processing clock: 3,600 seconds per month and 7,200 new, including a conservative 60-second May charge for the preceding metadata audit. Per-month disk: 6/8 GiB; combined new disk 14 GiB; all retained Stage 1 data 18 GiB. Process-tree RSS 2 GiB, free disk 10 GiB, available RAM 1 GiB before launch and 512 MiB during execution. Member/total expanded-byte and compression limits remain 1/2 GiB and 100:1. Durable 1,000-row reservations include unused EOF allowances; no refunds or automatic retry.

Each monthly accounting record links prior immutable debt. The combined record points to active monthly accounting for live debt; closed-month totals do not erase active reservations. Separate watchdogs enforce monthly, combined, retained, RAM, RSS and clock ceilings even during blocked calls. On an abrupt watchdog exit, the last durable monthly receipt and interruption bounds remain authoritative; do not restart automatically.

## Source evidence and admission

The original cached May and June ZIP SHA-256 values match prior local pins. Five May and six June CSV members match the prior local byte/CRC/SHA/header audit. Source listing sizes are previously recorded official evidence; the expected member lists are local snapshots. Provider checksums, remote byte identity, original retrieval receipts and independently published member lists remain NOT_VERIFIED. No new remote request is used to upgrade those claims. Source-snapshot admission does not prove calendar-window completeness or historical station identity.

## Incremental implementation

- Reuse existing archive streaming, canonicalization, types, counters, guards and manifest verifier.
- Authenticate the accepted parent before reading any new CSV row. April's complete accepted canonical population bootstraps the source cache; later manifests pin every immutable canonical input partition, retaining duplicate and quarantined occurrences.
- Seed a disk-backed SQLite identity ledger from accepted canonical inputs, not old source ZIPs. Advance global record indices without conflating them with fresh CSV reservations.
- Stream the final global ledger classification into new source-month canonical, quarantine, occurrence and directional-quality Parquet. Exact duplicates keep the first global occurrence; conflicting IDs quarantine every variant, including earlier accepted occurrences, in the new version. Earlier snapshots remain unchanged.
- Preserve raw timestamp text, provisional timezone/DST quarantine, unknown-ID quality accounting, unresolved production NULLs and FALSE replay eligibility.
- Check output hashes/counts/provenance/UTC and private cache authentication before publishing the accepted manifest plus COMPLETE anchor. Private zero-reparse reuse is the single required cache check per month.

## Validation before real processing

- Baseline tests/v2: 73 passed in 44.64s.
- New incremental tests first failed because parent ingestion was unsupported. The combined guard test failed before its controller existed. Exact-value fixtures then passed, including third-month late conflicts, inherited exact duplicates, missing IDs, no old ZIP parse, parent mutation refusal, no publication on cache failure, all-conflict zero-canonical case, automatic month progression and failure preventing June.
- Final compatible V2 run: 80 passed in 69.90s. Prior compatible regression run: 113 passed in 12.35s. These are 193 distinct tests across existing environments.
- Bare V2-environment pytest failed collection at tests/test_load_trips.py: unchanged missing dotenv. No dependency installed, and no single-environment full-suite PASS claimed.
- Independent pre-run static review found no Critical/Important issue. It inspected code/fixtures only, not real rows or measured execution feasibility.
- git diff --check passed with existing LF/CRLF warnings. Branch/HEAD remain stage/0-admission/f8b86c7141642e7b3f51451bd76b1e5b291ab07b; nothing staged/committed/pushed.

## Command and terminal result

Command: .venv-v2/Scripts/python.exe -B -m src.v2.data.cached_batches --execute-approved-may-june

Starting the command does not establish PASS. Terminal per-month/combined evidence will be recorded after the bounded sequence. Stage 0 remains CONDITIONAL_PASS; full Stage 1 and production historical/calendar eligibility are not claimed.

### Terminal result — BLOCKED, no June processing

Session 31766 exited 1. May streamed to final output construction, then the global
logical-content sort exhausted DuckDB's unchanged 1 GB temporary spill cap. The
private collection is not accepted: no May manifest, cache proof or completed
acceptance receipt exists. June's namespace was never created. The failed receipts
and original executed code remain preserved; later fixes were not the executed code.

Parquet footer observations: May source cache 4,694,878 rows; collection occurrences
8,555,249; quality rows 17,110,498; quarantine 58; canonical April/May partitions
3,860,342/4,694,366. These are unaccepted metadata counts, not independent source,
duplicate, endpoint or production-target admission proof. No original May
source-cache hash checkpoint was durably recorded before the failure.

Reservations remain 4,699,000 May and 12,427,000 cumulative. The failed monthly
receipt reports 2,687.8612360000843 seconds; the combined controller reports
2,747.9408685999224 new seconds including its prior 60-second audit charge.
The closure conservatively adds two 30-second metadata/preservation reservations
inside the same May 3,600 seconds. Charged May time is 2,807.9408685999224 seconds,
leaving 792.0591314000776 seconds and 801,000 rows. No debt is reset/refunded.
The original failure did not durably save RSS/disk peaks. Do not substitute later
measurements for them or claim fully measured resource compliance for that run.

Safe alternatives exhausted: the retained cache has no original hash anchor in
the inspected receipts; a current hash, recipe key, file ordinals or fresh ZIP byte
EOF cannot prove its row values came from that ZIP. The proposed verification-only
continuation was rejected in review and never executed. No post-failure CSV rows,
new downloads, June rows or other months were processed. A full source comparison
cannot fit the remaining May reservations. The next explicit resource amendment
is proposed in next_stage1_batch_proposal.md, not silently activated.

### Task-related corrections and fresh validation

- Bounded ordinal-range logical hashing replaces the whole-collection string sort;
  constrained synthetic fixture passes without increasing the spill cap.
- Future source checkpoints pin cache/member receipts into durable accounting
  before finalization. Recovery refuses a missing/changed original anchor before
  activating an addendum; newly computed hashes are not backdated.
- Independent source reconciliation derives classes from the authenticated source
  occurrences, not the producer's identity ledger. Verification launch requires
  the existing 1 GiB RAM reserve; runtime reserve stays 512 MiB.
- Future controller exception receipts include available resource measurements;
  original failed measurements remain unknown. No earlier evidence is overwritten.
- `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_cached_batches.py -q -p no:cacheprovider --tb=short`:
  10 passed in 25.53s.
- `.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short`:
  83 passed in 73.94s.
- `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short`:
  113 passed in 11.12s. This is 196 distinct cases across compatible environments,
  not a single-environment full-suite pass; the earlier missing-dotenv collection
  failure is preserved, and no dependency was installed.
- Independent static correction review found no remaining Critical/Important issue
  and confirmed BLOCKED. The reviewer did not examine real rows or run tests.
- A bounded 29.337587099988014-second preservation check authenticated all 14
  original April/failed/grant pins, inspected 169 preexisting nonignored files,
  found no deletions, and confirmed no source worker or June namespace. Present
  Stage 1 footprint 7,119,613,374 bytes; May 3,996,020,100; this check's peak RSS
  266,936,320 bytes. See may_june_closure.json for exact measurements and scope.

Decision: Stage 0 CONDITIONAL_PASS unchanged; April initial batch remains PASS;
May BLOCKED; June NOT_STARTED; full Stage 1 not PASS. Stop for the specific budget
decision, not routine monthly confirmation. Do not execute another source attempt.

## File changes against the preserved 169-file checkpoint

Modified:

- `artifacts/v2/ingest/source_inventory.json`
- `artifacts/v2/ingest/stage1_verdict.json`
- `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md` (execution status only)
- `docs/HANDOFF.md`
- `docs/PROJECT_STATUS.md`
- `docs/STAGE1_INGESTION.md`
- `docs/VERIFICATION_LOG.md`
- `src/v2/data/ingest.py`
- `src/v2/data/recovery.py`
- `src/v2/data/source_verify.py`

Created:

- `artifacts/v2/ingest/may_june_authorization.json` (original executed grant, preserved)
- `artifacts/v2/ingest/may_june_closure.json`
- `artifacts/v2/ingest/may_june_execution.md`
- `artifacts/v2/ingest/may_june_failure.json` (original failure, preserved)
- `artifacts/v2/ingest/next_stage1_batch_proposal.md` (proposal only)
- `artifacts/v2/ingest/stage1_verdict-before-may-june.json` (verified byte-identical backup)
- `configs/v2/cached_may_june.json`
- `src/v2/data/cached_batches.py`
- `src/v2/data/continue_cached.py` (unexecuted, fails closed for actual May)
- `src/v2/data/reconcile.py`
- `tests/v2/test_cached_batches.py`

No preexisting file was deleted. Existing affected-file backups, original executed
May code, accounting, scratch and failed/unaccepted Parquet are retained in the
Git-ignored Stage 1 namespace. Original V1 code, tests, metrics, figures, requirements,
CI and Git history are unchanged. Nothing is staged, committed, pushed or merged.
