# Fresh cached-May comparison and conditional June execution

Date: 2026-10-22. Status: implementation and synthetic validation; no new source rows parsed.

Owner authority: increase May by 3,898,000 reservations and 2,807.9408685999224
seconds. One fresh comparison cap 4,699,000 reservations/3,600 seconds; May total
9,398,000/6,407.9408685999224 seconds. Keep May disk 6 GiB, June 6,500,000/
3,600 seconds/8 GiB, combined new disk 14 GiB, total retained disk 18 GiB,
aggregate RSS 2 GiB and free disk 10 GiB. No refunds, resets, downloads or other months.

## Execution ledger

- Checkpoint: stage/0-admission at f8b86c7141642e7b3f51451bd76b1e5b291ab07b.
  Existing work fingerprint and affected-file backups are preserved locally.
- Ruling: reuse May Parquet in place, never rewrite the failed accounting. A new
  comparison receipt carries old debt and pins a newly earned source proof; the
  missing original anchor is not backdated. A source-proof checkpoint permits
  only zero-CSV continuation after later failure, within the same remaining clock.
- Shared interface: comparison → acceptance must authenticate the proof receipt
  and add its reservations, rather than the old zero-CSV equality-only addendum.
- Shared interface: May acceptance → June must carry amended combined ceilings,
  original disk baseline and all old debt. June's own ceiling remains unchanged.
- Preflight: durable source/recipe/candidate-preservation pins precede decoding;
  source proof is durably checkpointed immediately after complete comparison,
  before independent duplicate reconciliation, publication or cache checks.
- RED→GREEN: inherited offset unsupported; fresh-comparison entry missing; recipe
  rejection occurred after CSV use; source proof incorrectly included derived
  canonical outputs; interrupted pending/publication states could not resume;
  exhausted clock was rejected before being charged. Focused fixtures now verify
  all these behaviors, exact debt and zero-CSV source-proof continuation.
- Final review: two Important accounting/interruption findings accepted and fixed
  in one test-first pass. Failure closure charges guarded preflight even if it
  fails outside the phase handler, retains exhausted elapsed debt, and resumes
  from the maximum authoritative charge. Authenticated interrupted publication
  states finish without CSV decoding. Interrupted downtime is conservatively
  charged on the same system clock; a reboot consumes uncertain remaining time.
- Ruling: independent duplicate classification uses 32 bounded hash aggregates;
  no producer SQLite decisions are reused. Its later global join remains subject
  to the unchanged 512 MB DuckDB memory/1 GB spill and external 2 GiB RSS bounds.
  Actual large-source feasibility must be measured, not assumed from fixtures.
- Cache-only parent seeding uses bounded 10,000-row commits to avoid unnecessary
  disk-sync overhead; fresh CSV reservations remain 1,000 rows with no refunds.
- Fresh focused validation: 7 passed in 52.63s, including automatic June handoff,
  amended cumulative debt, unchanged June ceiling and no old-source CSV parsing.
- Prior-compatible regression validation: 113 passed in 20.89s. Bare V2 pytest
  collection remains blocked by unchanged missing dotenv in test_load_trips.py;
  no dependency was installed. Exact whole-directory V2 total is recorded below.
- Whole V2 directory: 90 passed in 134.51s. `git diff --check` and explicit Python
  compilation checks passed. All code was frozen in may_comparison_authorization.json
  after the focused interruption/handoff checks; no original grant was changed.
- Command started: `.venv-v2/Scripts/python.exe -B -m src.v2.data.may_compare
  --execute-approved-comparison-and-june`, session 29478. This is not a PASS claim.
  The new comparison receipt charges all old debt; no CSV decoding can begin until
  the new preflight provenance file is durable. May source proof must precede
  expensive downstream verification. June remains conditional on full May admission.
- Live observed checkpoint: all 4,694,878 May rows matched every canonical field
  and inherited provenance ordinal; all five original cached members passed EOF
  byte/hash/CRC checks. New reservations are exactly 4,699,000, cumulative Stage 1
  17,126,000. New source proof SHA-256 is
  `a32b0b484ed6fcd65a8bb45aead9e89e9a09d1faf72a20835487585698e4715e`, pinned by
  the comparison receipt under `data/v2/stage1/may_initial/comparison/`.
  This is a newly earned anchor, not the missing original anchor. No further May
  CSV parsing is authorized; subsequent verification uses the checkpoint and
  retained typed outputs. May admission/cache proof remains pending at this point.
- Session 29478 then exited 1 in the first wide output-comparison join: a global
  identity hash build exhausted DuckDB's internal 512 MB allocation limit. The
  aggregate RSS ceiling was not exceeded (peak 1,410,519,040 bytes); the original
  source proof and all reservations remain valid and unchanged. The failed phase
  took 1,245.9670098000206 seconds. Conservative current May debt is the maximum
  of receipt/closure/resource clocks, 4,053.907878399943 seconds, leaving about
  2,354.032990199979 seconds. The additional source-row allowance is exhausted.
- Scoped correction: materialize only the current bounded source-key set before
  comparing wide fields; sum independently classified outcomes across all batches.
  A one-row-batch fixture verifies global totals, duplicate classes and inherited
  source values. No DuckDB memory/spill, RSS, disk or runtime gate was increased.
- The correction also labels fresh acceptance with the amended active limits,
  and includes later failure-resource clock measurements in resume debt. New
  regression first failed on the stale resource clock, then passed. Original
  failed receipts and executed code are preserved in separate immutable records.
- Authentication: the executed source_verify.py backup hash matches the frozen
  original grant; AST comparison confirms compare_stream is unchanged. A new
  correction receipt pins current verifier code and the old source proof. Only
  `--resume-proof-only` is allowed: no CSV decoding or budget reset is authorized.
- Corrected validation: 91 V2 tests passed in 122.42s; 113 prior regressions passed
  in 11.60s. Bounded one-row comparison totals and amended receipt-limit fixtures
  first failed, then passed. The newer failure-resource clock regression also
  passed without discarding its later elapsed charge.
- Corrected command: `.venv-v2/Scripts/python.exe -B -m src.v2.data.may_compare
  --execute-approved-comparison-and-june --resume-proof-only
  --authorization may_comparison_correction-001.json`, live session 53797.
  May started this continuation with 2,354.032990199979 seconds remaining.
  Original source comparison, failed receipts, output Parquet and source-proof
  hash remain unchanged. At the current live checkpoint, 2,000,000 collection
  records passed independent field/outcome/endpoint comparison; admission is pending.

## Terminal decision — BLOCKED_RUNTIME_EXHAUSTED

Session 53797 exited 1. The limit was raised from ResourceGuard during digest of
preserved files, after the independent reconciler and typed manifest verifier had
returned. No candidate descriptor was saved, no private cache check ran and no
accepted May manifest exists. June's workspace was not created. There is no live
source worker or writer lock. The source proof remains pinned and valid; no further
CSV decoding, source hashing or real-output processing was executed after the stop.

The completed fresh source comparison covered 4,694,878 rows/five verified members.
New reservations were 4,699,000; May cumulative reservations 9,398,000; Stage 1
cumulative 17,126,000. Zero additional source rows were parsed in continuation.
Full measured May charge is 6,408.011147199897 seconds; new comparison/continuation
charge 3,600.0702785999747. The 70 ms conservative closure excess over the nominal
counter includes startup and synchronous stop/receipt overhead. It is retained,
not capped or refunded, and does not authorize further work or a larger ceiling.

Both guarded attempts together recorded peak process-tree RSS 1,466,744,832 bytes,
May disk 4,535,975,681 bytes and total retained Stage 1 disk 7,659,798,110 bytes.
Minimum available RAM was 8,568,246,272 bytes and minimum free disk 124,354,600,960.
Thus RAM/disk guards did not block admission; the remaining blocker is runtime.

Original May failure/combined records and grant hashes are unchanged. Source proof,
both new failures, closed debt and all candidate data remain local and preserved.
91 V2 tests passed in 122.42s; 113 prior regressions passed in 11.60s. Bare V2
collection retains the unchanged dotenv error; no dependency was changed. The
source-comparison function is AST-identical across the scoped verification fix.

Status: Stage 0 CONDITIONAL_PASS unchanged; Stage 1 IN_PROGRESS, April initial
batch PASS, May unaccepted/BLOCKED, June NOT_STARTED, no Stage 2. No download,
training, PostgreSQL write, dependency or Git mutation. No quality gate weakened.

Next action is proposed in next_stage1_verification_only_proposal.md: zero new
CSV rows and unchanged physical limits; proposed at most 1,800 verification-only
seconds after a synthetic hot-path profile and durable phase-checkpoint correction.
Runtime minimum is not verified and no PASS is promised. This is an explicit new
approval boundary, not a routine monthly confirmation. June remains conditional
and its original allowance is wholly unspent.

## Final file inventory

Modified:

- `artifacts/v2/ingest/source_inventory.json`
- `artifacts/v2/ingest/stage1_verdict.json`
- `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`
- `docs/HANDOFF.md`
- `docs/PROJECT_STATUS.md`
- `docs/STAGE1_INGESTION.md`
- `docs/VERIFICATION_LOG.md`
- `src/v2/data/continue_cached.py`
- `src/v2/data/ingest.py`
- `src/v2/data/source_verify.py`
- `tests/v2/test_cached_batches.py`

Created:

- `artifacts/v2/ingest/may_comparison_authorization.json`
- `artifacts/v2/ingest/may_comparison_closure.json`
- `artifacts/v2/ingest/may_comparison_correction-001.json`
- `artifacts/v2/ingest/may_comparison_execution.md`
- `artifacts/v2/ingest/may_verified_fields_observation.json`
- `artifacts/v2/ingest/next_stage1_verification_only_proposal.md`
- `artifacts/v2/ingest/stage1_verdict-before-comparison-closure.json`
- `src/v2/data/may_compare.py`
- `tests/v2/test_may_comparison.py`

No preexisting nonignored file was deleted. Local affected-file backups and
executed-code snapshots are preserved under data/v2/stage1/checkpoint-20261022-may-comparison/.
New private source proof, failure/acceptance receipts and bounded verification artifacts
remain in may_initial/comparison/. Original April acceptance and failed May/combined
receipts remain unchanged; V1 code/tests/metrics/figures and Stage 0 evidence are untouched.

Final metadata validation passed: all source-safe JSON parses, original/current receipt
hashes match, inventory remains 24 unique months/3 cached/21 required, counters and
truthful admission status reconcile. git diff --check passed with preexisting line-ending
warnings. Branch/HEAD unchanged, index empty; no commit/push/merge.
