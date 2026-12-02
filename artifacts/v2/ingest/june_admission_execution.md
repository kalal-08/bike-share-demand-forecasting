# June checkpoint admission execution record

## Authorization and preservation

The owner explicitly approved a prospective June working-set increase from 8 to
10 GiB and only the remaining 3,062.1589809000725 processing seconds. The new
`june_admission_authorization.json` pins 60 existing receipts, 17 original executed
code versions, 22 current verification/configuration files and metadata for all
239 preexisting private Stage 1 files. The old grant, old overshoot and failed
debt remain unchanged. This receipt does not authorize acquisition or the other
21 months. Stage 0 remains CONDITIONAL_PASS; Stage 2 is not started.

## Implementation rulings

- Retain the current checkout and all existing dirty work; no worktree, commit,
  cleanup or dependency installation is required or authorized.
- Reuse the already independently proven SQLite identity ledger only after its
  byte hash, source proof and independent proof still authenticate. Export a
  bounded narrow comparison reference instead of rebuilding duplicate decisions.
- Reuse the retained completed Parquet in place. A new accepted manifest can
  reference only a normal `accepted` directory in the same Stage 1 workspace.
  The shared verifier and manifest-bound reader resolve the same explicit root.
  Original failed accounting is never rewritten to claim completion.
- Anchor current output hashes prospectively before expensive verification.
  These new pins are not backdated producer evidence. All output values must
  independently reconcile against the authenticated source inputs and proven
  identity decisions before admission.
- Reserve 512 MiB for the bounded identity export, at most 1 GiB DuckDB spill
  and existing safety margins before allocation. Physical and cumulative limits
  remain binding; no full-output copies are needed.
- Continue checkpoints only with their descriptor/code scope and byte pins;
  inherit every terminal attempt charge. A terminal resource stop is preserved,
  cannot be automatically retried, and makes this attempt reader-ineligible.

## Synthetic validation and review

New no-copy/identity tests failed first, then passed. The integration fixture
proves missing ride IDs, exact row/endpoint reconciliation, rejection of changed
output values and broken proofs, and interrupted cache publication. A reviewer
identified non-resumable checkpoints and resource failure after publication.
Regression fixtures now require checkpoint-only cache recovery without repeating
valid comparison, inherited failed runtime debt, and reader rejection after a
post-publication resource failure or watchdog receipt.

Commands executed before authentic processing:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_june_admission.py -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_verification_safeguards.py tests/v2/test_collections.py tests/v2/test_june_finalize.py -q -p no:cacheprovider --tb=short
.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short
git diff --check
```

Results: 8 admission tests passed in 11.68 seconds; 34 related tests passed in
31.31 seconds; 113 original/Stage 0 regressions passed in 11.20 seconds. Diff
check passed, with only existing CRLF conversion warnings. A broader V2 run
had 134 passes and the previously observed Windows subprocess native exit
3221225477 instead of deliberate exit 91 in
`test_abrupt_cache_exit_has_no_accepted_manifest`. Its isolated rerun passed;
a subsequent broader run passed 137 tests in 103.47 seconds. The native-exit
cause is not established. No dependency or unrelated test was changed.

## Authentic execution

NOT_STARTED at creation. The frozen operator is:

```powershell
.venv-v2/Scripts/python.exe -B -X faulthandler -m src.v2.data.june_admit --execute-approved-june-admission
```

This command cannot decode CSV, download, rebuild completed outputs or start a
later month. The result, private phase proofs and terminal accounting determine
admission; this execution plan itself is not PASS evidence.

The final frozen-code regression run passed 137 V2 tests in 116.93 seconds.
The authentic operator then started in session 64438, Python worker PID 34964
(wrapper PID 4916). `data/v2/stage1/june_admission_1/launch-001.json` pins this
attempt and authorization. Original proof/lineage authentication passed in
20.689 seconds, durable output descriptor creation in 6.745781 seconds and
identity-proof reuse/export in 50.487610 seconds. No CSV was decoded.
All-output correspondence is running; do not restart or infer acceptance from
the existence of Parquet or the output descriptor. Poll the confirmed worker
handle and read phase/terminal evidence first.

## Terminal outcome — BLOCKED, not accepted

Session 64438 is terminal, reported exit 1; no worker remains.
`june_admission_closure.json` is the authoritative administrative closure.
The runtime watchdog stopped correspondence before the full 13,939,717-row
population completed. Last observed stdout progress: 11,500,000; exact progress
at termination is NOT_VERIFIED. It is not a completed range/admission proof.
No typed/cache/preservation-postcheck/candidate/publication stage was reached.

| Operation | Seconds | Outcome |
| --- | ---: | --- |
| Frozen execution-lineage authentication | 0.078 | PASS |
| Source/parent/receipt/recipe authentication | 20.689 | PASS |
| Current output hashes and durable descriptor | 6.746 | PASS, prospective only |
| Pinned independent identity proof/export reuse | 50.488 | PASS |
| Full output-value correspondence | 2,982.111 | INTERRUPTED; duration derived from terminal clock |
| Typed verification, post-authentication, cache, publication | — | NOT_EXECUTED |

Charged 3,062.2889724000124 seconds against 3,062.1589809000725, retaining the
0.12999149994-second sampled shutdown overshoot. June cumulative is
8,400.318240199937 seconds; Stage 1 cumulative is 19,187.597926199785.
Zero processing allowance remains. Zero new CSV rows or reservations; prior
5,390,000 June / 22,516,000 cumulative remain unchanged. No downloads or other
month processing was launched. No cleanup or Git mutation occurred.

Guard-measured RSS peak: 1,674,543,104 bytes; sampled June working set:
8,822,602,808 bytes under 10 GiB; minimum free disk 129,244,078,080 bytes;
minimum available RAM 4,403,748,864 bytes. Post-stop Stage 1 retained size:
16,225,378,582 bytes, including the 193,470,902-byte new namespace. Aggregate
peak Stage 1 disk was not durably recorded at abrupt termination; do not present
the final retained size as a directly measured aggregate peak. The runtime
boundary, not RAM/disk/source integrity, stopped this attempt.

Administrative closure rechecked all 60 old small-file pins, 17 original code
versions and 22 frozen verification/configuration files: no mismatch. All 239
preexisting private paths and lengths match; numeric timestamp rounding is
compatible. However, JSON number serialization lost precision in large NTFS
ticks. That grant field is not an exact timestamp baseline. It was not silently
rewritten; future timestamp fingerprints must serialize ticks as strings.
Post-stop large-file authentication was not repeated outside the exhausted clock.

Existing finalizer metrics remain **NOT new admission evidence**: 13,939,717
occurrences, 13,939,176 canonical rows, 483 exact duplicates and 58 conflicting
occurrences across 29 IDs. Historical station validity/calendar completeness
remain NOT_VERIFIED; production eligibility stays NULL and replay FALSE.
April/May source-only acceptance and Stage 0 CONDITIONAL_PASS remain unchanged.

Next decision: `next_june_admission_proposal.md`. The remaining-21-month plan is
prepared but not executable now: June admission and an approved source-once pilot
are prerequisites. No automatic retry is authorized. The full thread goal is
not achieved because June remains unaccepted.

## Files changed in this continuation

- Code: `src/v2/data/june_admit.py` (new); `verification.py`, `ingest.py`,
  `collections.py`, `source_verify.py` (modified in that directory).
- Tests: `tests/v2/test_june_admission.py` (new).
- Documentation: `docs/HANDOFF.md`, `PROJECT_STATUS.md`, `VERIFICATION_LOG.md`,
  `BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md` (execution note only), `STAGE1_INGESTION.md`.
- New evidence/plans: `june_admission_authorization.json`, this execution record,
  `june_admission_closure.json`, `remaining21_execution_plan.md`,
  `next_june_admission_proposal.md`, and final validation receipt.
- Current evidence updated: `stage1_verdict.json`, `source_inventory.json`,
  `remaining21_budget_proposal.md` (historical proposal cross-reference).
- Twelve ignored pre-change backups under
  `data/v2/implementation/june-admission-20261022/`. The prior verification helper
  was reconstructed without the new root resolver and its SHA-256 matched the
  recorded pre-change hash exactly.
- Private attempt: `data/v2/stage1/june_admission_1/`; eight retained files,
  including descriptors, source-safe proofs/accounting and the identity reference.
  No existing raw/canonical/failed files were deleted or rewritten.
