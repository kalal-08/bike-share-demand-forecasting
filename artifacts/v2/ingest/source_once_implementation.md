# Stage 1 source-once implementation record

Authorization: the owner's 2026-10-22 implementation request permits code,
synthetic tests, ADR-0010 and canonical C2/F/P2 updates only. It grants no real-data
execution, migration, cleanup, downloads, new limits, Git mutation or Stage 2.

## Execution ledger

- Preflight: branch `stage/0-admission`, HEAD `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`;
  no ingestion worker. Existing dirty work remains preserved.
- Original code/document backups: ignored `data/v2/implementation/source-once-20261022/`.
  Stage 1 before changes: 239 files, 16,031,907,680 bytes; 105 small private pins.
- Shared interfaces: bounded verification and output checkpoints serve existing
  producers; logical collections consume authenticated, target-independent Parquet.
- Ruling: retain the existing checkout and do not commit or delete workflow
  scratch; explicit owner preservation/no-Git instructions override workflow defaults.
- Ruling: use immutable per-generation SQLite decision deltas, not a mutable global
  latest index. Readers follow the pinned parent chain; cost is additional bounded
  lookups, whose full-history performance still requires an authorized pilot.
- Ruling: monthly objects alias authenticated existing source caches instead of
  copying them. Endpoint ledgers are streamed from the same canonical fields,
  avoiding another permanent copy; all occurrences remain available.

Implementation and synthetic verification are complete within this library-only
scope. June remains BLOCKED; authentic pipeline integration/admission is not claimed.

- Task 1: three new safeguard tests failed before implementation (missing helpers
  and missing descriptor). After changes, 13 safeguard/June tests passed in 16.57s.
- Task 2: eight collection/retention tests failed before implementation. The first
  implementation correctly refused the fixture's 256-MiB disk allowance because
  verification reserves a 1-GiB spill maximum. Corrected only the synthetic guard
  to 2 GiB; no approved real-data cap changed. Eleven focused tests then passed
  in 9.50s. Further compatibility/adversarial checks are in progress.

- Independent final review: one read-only reviewer reproduced three issues with
  synthetic data: unaccepted legacy sibling descriptors could select unrelated
  accepted data; parent roots were not bound to the child; and a pointer saved
  before its verification proof could prevent otherwise safe checkpoint recovery.
  Each issue received a failing regression before the final fix pass. The focused
  three-case rerun passed in 3.87s. No reviewer modified repository files.
- Final: fixed legacy manifest binding — `test_legacy_reader_rejects_unaccepted_sibling_manifest` RED/GREEN.
- Final: fixed cross-root lineage — `test_parent_from_another_root_is_refused_before_writes` RED/GREEN.
- Final: fixed missing proof-write recovery — `test_interruption_before_verification_proof_write_can_recover` RED/GREEN.
- Additional tests proved unsupported policy refusal and reuse of authenticated
  completed identity verification; both failed before their corresponding fixes.
- Final caller sweep: the three older producer/recovery entry points also lacked
  pre-verification descriptors. Their existing synthetic integrations were
  strengthened to require a matching descriptor before typed verification; all
  three failed, then passed in 8.40s after the shared helper was applied. May's
  descriptor is stored in its versioned verification namespace, preserving prior
  failed-output evidence. No old operator command was executed on authentic data.
- Regression history: the first broader V2 run had two message-compatibility
  failures while correctly refusing corrupt provenance; messages were corrected.
  A later run had 125 passes and one Windows native subprocess exit `3221225477`
  instead of the fixture's intentional exit 91. Its isolated rerun passed in 3.94s;
  the cause is not established. No dependency or unrelated test was changed.
- Environment limitation reproduced: bare `.venv-v2` collection fails at
  `tests/test_load_trips.py` with `ModuleNotFoundError: No module named 'dotenv'`.
  V1 regressions passed separately: 113 tests in 21.12s. No installation was made.

## Contract-to-code traceability

- `verification.py`: exact bounded ordinal uniqueness, phase-space preflight and
  output descriptors. All five producer/recovery paths (`ingest.py`,
  `june_finalize.py`, `source_verify.py`, `recovery.py`, `continue_cached.py`) pin
  descriptors before typed checks. Verification-only readers remain non-mutating.
  Existing scientific conversions and published bytes are unchanged.
- `collections.py`: source-proof admission, immutable monthly object aliases,
  per-generation bounded SQLite deltas, exact independent new-month identity
  reconciliation, stable first-admitted representatives, pinned parent chains,
  one legacy/new reader, atomic fail-closed publication and authenticated recovery.
- `reconcile.py`: one shared directional endpoint projection for physical and
  logical collections, preserving unknown production identity and FALSE replay.
- `retention.py`: exact-file, dependency-aware dry runs only. It exposes no delete
  operation and always reports that reader checks, complete dependency census and
  owner cleanup approval remain necessary.
- ADR-0010 and canonical C2/F/P2 freeze the storage decision without changing
  timestamp, known-ID target, leakage, NULL/zero, replay, source rights or gates.

## Synthetic cost evidence

An isolated 2,048-occurrence/two-month fixture (1,536 canonical, 512 exact
duplicates, 4,096 directional records) completed publication plus logical reads
in 2.2760396000230685 seconds. New generation files totaled 191,330 bytes; zero
Parquet copies and zero source CSV rows. End-of-test process RSS was 155,688,960
bytes, not a measured peak. This fixture does not establish real-month throughput
or prove the proposed 80-GiB/2–4-hour envelopes.

## Bounded next real-data proposal — not authorized

1. Complete June only under a separately approved recovery grant and physical
   amendment. Its existing 8-GiB cap is unchanged; the proposed 10 GiB is unapproved.
2. After that, propose one April-only source-once pilot using its authenticated
   retained Parquet and original source/recipe receipts: zero downloads, zero CSV
   rows/reservations, no full-history copies and no other month. First implement
   an explicit authentic source-proof bridge and connect the library to existing
   durable batch resource/failure accounting; library publication receipts are
   not a replacement budget ledger or execution authorization.
3. Proposed pilot ceilings: 7,200 cumulative processing seconds including recovery,
   2.75 GiB additional disk from a freshly recorded baseline, 18 GiB total retained
   Stage 1 disk, 2 GiB aggregate RSS, 10 GiB free, 1 GiB RAM before launch/512 MiB
   runtime. Identity delta allocation at most 512 MiB, configured spill at most
   1 GiB, explicit rollback-journal/buffer reservations. These are proposals, not
   approved limits or completion guarantees; recalculate after June.
4. Preserve every existing failed receipt and the 22,516,000 charged reservations.
   Use separate pilot accounting; do not borrow or reset April/May/June allowances.
5. Stop if provenance bridging, preflight space or any integrity requirement fails.
   No fallback CSV parse, cleanup, extra month or model stage is authorized.

## Final validation

- `.venv-v2/Scripts/python.exe -B -X faulthandler -m pytest tests/v2 -q -p no:cacheprovider --tb=short`:
  129 passed in 100.21s after the final review fixes and complete caller sweep.
- `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short`:
  113 passed in 10.89s in the unchanged V1 environment.
- `.venv-v2/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`:
  collection failed with the existing missing `dotenv` import; not presented as a
  unified-environment PASS.
- Strengthened publication-boundary fixtures use the actual unpublished manifest
  hash, not a deliberately incorrect hash. All four passed in 4.95s.
- Final isolated two-month profile: 2,048 occurrences, 1,536 canonical, 512 exact
  duplicates, 4,096 endpoints; 2.5277881999500096 seconds; 193,222 new generation
  bytes; zero Parquet copies and zero CSV rows. End RSS 154,480,640 bytes, not peak.
- No deferred reviewer findings or additional architectural rulings. The native
  Windows crash observed in an earlier run remains unexplained; isolated and
  final full-suite reruns passed. No dependency or unrelated test workaround.

## Exact changed files

Modified existing code: `src/v2/data/ingest.py`, `src/v2/data/reconcile.py`,
`src/v2/data/june_finalize.py`, `src/v2/data/source_verify.py`,
`src/v2/data/recovery.py`, `src/v2/data/continue_cached.py`.

New code: `src/v2/data/verification.py`, `src/v2/data/collections.py`,
`src/v2/data/retention.py`.

New tests: `tests/v2/test_collections.py`, `tests/v2/test_verification_safeguards.py`.
Strengthened existing tests: `tests/v2/test_source_verification.py`,
`tests/v2/test_recovery.py`, `tests/v2/test_may_comparison.py`.

Documentation: `docs/adr/0010-source-once-logical-collections.md` (new),
`docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md` (C2/F/P2 only), `docs/HANDOFF.md`,
`docs/PROJECT_STATUS.md`, `docs/VERIFICATION_LOG.md`.

Evidence: this report and `source_once_validation.json`. Thirteen original
code/document backups are local under the ignored implementation directory.
No existing evidence, raw data, private Stage 0/1 output or failure receipt was
deleted or rewritten. The final validation receipt records preservation checks.

Preservation check: all 105 pre-change private small-file pins match. Stage 1
still has exactly 239 files and 16,031,907,680 bytes. The sorted path/length/write-
time fingerprint is unchanged: `6b6e133c76e5825ecb69f8c0f07d9ca5e141b5ac8212195603dc8e358cfb9715`.
Large source/output hashes were deliberately not recomputed. No source worker
is active; branch/HEAD and empty index are unchanged. `git diff --check` passed
with only the pre-existing Stage 0 line-ending warnings. Tracked V1 source,
README, SQL, requirements and workflows have no changes. All work remains local,
unstaged and uncommitted.
