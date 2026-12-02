# May verification extension and conditional June — 2026-10-22

## Authority and preserved baseline

The owner approved up to 1,800 additional May verification seconds, zero additional
May CSV rows/downloads and no physical-limit increase. The separate frozen grant
is `may_verification_extension-001.json`. Prior May charge is
6,408.011147199897 seconds, including all failed attempts and conservative closure
overhead; the amended ceiling is 8,208.011147199897 seconds. No debt was refunded.
June remains conditional on May acceptance, with its unchanged 6,500,000-row,
3,600-second and 8-GiB limits. Other months and Stage 2 are excluded.

Branch/HEAD remain `stage/0-admission` /
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`. Existing work was preserved, with
small edited files and the two pre-extension live accounting records backed up
under the ignored `data/v2/stage1/checkpoint-20261022-may-extension/` directory.
Original failure receipts, accepted April accounting/manifest and durable May
source proof are pinned by the extension. No Git mutation occurred.

## Necessary implementation corrections

- Reuse the existing source proof without CSV decoding. Previous independent
  field-comparison success was observed, but no manifest/logical digest survived.
  Reconstruct only that missing process-issued descriptor from authenticated
  Parquet; do not invent it from the observation-only report.
- Persist independent metrics and typed-verification results in hash-bound,
  non-admitted checkpoints before post-verification authentication. Resume tests
  demonstrate that valid saved comparisons are not unnecessarily repeated.
- Avoid redundant foreground resource sampling for every 1-MiB hash chunk.
  Deadline checks remain immediate; the independent 100-ms watchdog and all
  RSS/disk/free-space/available-RAM limits remain unchanged. This change is scoped
  to Stage 1 guards, not the preserved Stage 0 implementation.
- Record operation timings for authentication, comparison, parsing, cached-parent
  reconciliation, output finalization, cache verification and publication. The
  outer monthly clock includes every operation, not merely source parsing.

## Preparation validation

Commands executed in the existing environments:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_may_comparison.py tests/v2/test_cached_batches.py -k 'postauth or frequent_foreground' -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_may_comparison.py tests/v2/test_cached_batches.py -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_may_comparison.py -k extension -q -p no:cacheprovider --tb=short
.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short
git diff --check
```

Two initial regression cases failed for the missing checkpoint/sampled guard;
after correction, 20 focused tests passed in 23.62 seconds. The subsequent V2
suite passed 93 tests in 58.29 seconds; two added extension-authority cases passed
in 0.28 seconds. The prior-code suite passed 113 tests in 11.98 seconds in its
separate compatible environment. A bare suite in `.venv-v2` still fails collection
at `tests/test_load_trips.py` because `dotenv` is absent there; no dependency was
installed and no test was silently omitted. Diff checking passed with existing
Stage 0 CSV/JSONL line-ending warnings only.

A three-trial synthetic 32-MiB hash benchmark with 100 companion files measured
median 0.6240101000294089 seconds for the original guard versus
0.050790000008419156 seconds for the Stage 1 sampled guard. SHA-256 values matched.
This measures one hot path, not a prediction or guarantee of real verification
duration. Synthetic preparation time does not consume or reset source accounting.

## Real execution

```powershell
.venv-v2/Scripts/python.exe -B -m src.v2.data.may_compare --execute-approved-comparison-and-june --resume-proof-only --authorization may_verification_extension-001.json
```

Session 73596 is terminal, reported exit 1. June's watchdog receipt records
`runtime ceiling`; no source worker remains. The stale combined continuation
inherited a previous May OOM error. That is not evidence of a June OOM. Original
ACTIVE/stale receipts and the writer lock remain preserved, not reset.

## May — accepted source snapshot

Manifest SHA-256:
`9cdda66509fc0a768ff09b2873f30d857d5b6a0f00bee618577cd3c2aa31138e`.
The extension used **1,502.0266827000305 / 1,800 seconds** and **zero CSV rows**.
The accepted receipt records 7,910.020591199864 cumulative May seconds; the slightly
later controller measurement gives the conservative maximum 7,910.037829899928.
The closure carries that maximum without rewriting acceptance or refunding debt.

| May operation | Seconds | Result |
| --- | ---: | --- |
| Source checkpoint/protected files | 4.923848 | PASS |
| Recipe/accepted April authentication | 19.072082 | PASS |
| Retained files/pinned ZIP | 10.363881 | PASS |
| Independent comparison/logical digest | 1,227.872213 | PASS, durable checkpoint |
| Typed manifest verification | 110.552653 | PASS, durable checkpoint |
| Post-verification preserved-file hashes | 8.114531 | PASS |
| Zero-source-reparse cache | 113.176278 | PASS |
| Atomic manifest publication | 0.019475 | PASS |

Miscellaneous receipt, ordinal-query and startup/closure time is also included in
the binding overall clock. The independent descriptor had to be reconstructed
because it was not saved previously; the valid source proof was reused.

April–May reconciliation: 8,555,249 source occurrences = 8,554,708 canonical +
483 exact duplicates + 58 conflicting-ID occurrences across 29 IDs. All conflicting
variants are excluded. Quality rows: 17,110,498, one per direction/occurrence.
Missing IDs: departures 4,381, arrivals 22,047; nonempty IDs remain historically
unverified. Both timestamp directions have 8,555,249 unambiguous endpoints.
Production eligibility stays NULL and linked replay FALSE. May reservations remain
9,398,000; cumulative before June 17,126,000.

## June — runtime BLOCKED, not accepted

Six members reached EOF/hash/CRC checks: **5,384,468 source rows**, **5,390,000
reservations**, **22,516,000 cumulative reservations**. A source-cache checkpoint
was hash-pinned before finalization. Its small receipt matches; large source-cache
bytes were not reauthenticated after the runtime stop.

| June operation | Seconds | Result |
| --- | ---: | --- |
| Accepted May authentication | 108.388860 | PASS |
| Cached parent identities | 1,135.730367 | PASS |
| CSV conversion/identity writes | 1,540.770703 | PASS; six members EOF |
| Cross-month finalization/writes | No durable phase closure | Interrupted |
| Final output auth/typed checks/cache/publication | Not executed | No admission |

The watchdog recorded **3,600.1882486999966 seconds**, retained without capping
or refund. The last reported finalization progress was 3,670,016 of an expected
13,939,717 input occurrences. Partial outputs do not prove output completeness.
The stale finalization timer's current monotonic age includes downtime and is not
processing time. No candidate/accepted June manifest or successful cache exists.

## Resources and preservation

May extension peak RSS: 1,465,036,800 bytes; peak May disk: 4,626,270,059 bytes;
minimum free disk: 123,944,546,304 bytes. June stop receipt: peak RSS
1,465,036,800 bytes, peak local disk 4,122,736,298 bytes, minimum available RAM
7,595,003,904 bytes, minimum free disk 123,130,392,576 bytes. RSS includes
same-process lifetime peaks and may retain a prior phase's peak. Physical bounds
did not cause this stop. Current retained Stage 1 disk is 11,526,329,634 bytes;
this current footprint is not a measured historical total-disk peak.

Frozen code pins, original failed receipts, accepted April/May manifests and both
May phase checkpoints match. Source proof and June checkpoint receipt pins match.
Original June ACTIVE accounting, stale lock, unfinished phase record and partial
files remain preserved. No source CSV/Parquet scans occurred after exhaustion.
The separate terminal authority is `may_verification_extension_closure.json`.

Final tests: **95 V2 passed in 61.29s**, **113 V1/prior passed in 19.66s** in
their separate compatible environments. The fresh bare `.venv-v2` collection
still failed on missing `dotenv`; no dependency changed. Diff checking passed with
existing Stage 0 line-ending warnings. Synthetic test time does not reset budgets.

## Changed files

- Code: `src/v2/data/cached_batches.py`, `continue_cached.py`, `ingest.py`,
  `may_compare.py`.
- Tests: `tests/v2/test_cached_batches.py`, `test_may_comparison.py`.
- Existing docs: master plan execution status only, `PROJECT_STATUS.md`,
  `HANDOFF.md`, `STAGE1_INGESTION.md`, `VERIFICATION_LOG.md`.
- Existing evidence: `stage1_verdict.json`, `source_inventory.json`.
- New evidence: extension authorization, this report,
  `may_verification_extension_closure.json`, `next_stage1_june_checkpoint_proposal.md`.
- Private backups, runtime receipts and source/derived files remain Git-ignored.
  No existing file was deleted, no Git mutation or V1 change occurred.

## Stop and next approval

Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; April/May accepted source-only
snapshots, June BLOCKED; Stage 2 NOT_STARTED. Exactly 24 target months, three
cached raw archives and 21 required. Historical station validity, calendar
completeness, provider checks and full-history admission remain unverified.

Next proposal: one zero-CSV June checkpoint-based finalization/verification attempt,
with a proposed 4,800-second extension and unchanged physical limits. That cap is
not a proven minimum or guarantee. No such work was executed. Do not rerun the
current exhausted namespace, borrow May time or start another month. No downloads,
training, PostgreSQL writes, dependencies, Git mutations or Stage 2 occurred.
