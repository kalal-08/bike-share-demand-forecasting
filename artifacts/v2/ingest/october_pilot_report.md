# October 2024 fresh-source pilot

Date: 2026-10-24. Verdict: **PASS — SOURCE_SNAPSHOT_ONLY**.

Reporting correction, 2026-10-25: read `october_reporting_corrections.json`
alongside the original hash-pinned validation. Its `archive_http_requests=2`
is correct: two transfer-attempt receipts are retained. The first timed out at
882,900,992 bytes; the second resumed the authenticated prefix. The later audit's
single-attempt interpretation was incorrect. Observed application payload was
1,006,668,450 bytes; charged payload
reservations were 1,007,717,026 bytes. Neither counter is reduced. The legacy
`peak_additional_disk_bytes` field represents total retained Stage 1 logical
bytes, not new October-owned storage. Original private receipts remain unchanged.

October acquisition, one-pass ingestion, independent verification, cache checks
and scoped scratch cleanup completed. Four of the 24 target months now have
accepted source-once collections; 20 remain. This is not full Stage 1 PASS or
production forecasting-label admission. Stage 0 remains CONDITIONAL_PASS and
Stage 2 has not started.

## Sources, lineage and exact counts

The official source was
`https://s3.amazonaws.com/tripdata/202410-citibike-tripdata.zip`.
The 1,006,602,893-byte ZIP is stored once in `data/raw/`, beside the preserved
April, May and June originals. Acquisition used two archive HTTP attempts, after
two bounded metadata requests. Total observed application payload was
1,006,668,450 bytes, including the 65,557-byte metadata suffix. Durable payload
reservations were 1,007,717,026 bytes, including unused charged reservations.

- ZIP SHA-256: `44c1fa43aa217dd742f04ebe2ce3b7f533bb27ff01d358bf6d41f83e92a7fbc2`.
- Accepted manifest SHA-256: `2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d`.
- Pinned June parent: `a577d839a48ba53f0cf3055942f94e4050eef179ee419587d285bbe280db0dc4`.
- Private manifest: `data/v2/stage1/october_202410_1/accepted/manifest.json`.
- One immutable monthly object: 921,573,256 bytes; SHA-256
  `0acef962b1e3edcb22bcefff1fac3030a9ad3cebda673aaa9fd028d1eeefeb6e`.
- Immutable identity generation: 581,279,744 bytes. No older trip object was copied.

All six CSV members reached verified EOF, with SHA-256 and CRC checks. Members
`_1` through `_5` contain 1,000,000 rows each; `_6` contains 150,054. The admitted
central-directory order was preserved in provenance. All **5,150,054** October
rows reconciled. The independent verifier checked all 5,150,054 identity keys
across 32 durable partitions. October introduced no exact duplicates, conflicting
IDs, missing ride IDs or affected parent decisions.

The four-month collection contains 19,089,771 source occurrences, 19,089,230
canonical rides, 483 exact-duplicate occurrences and 58 conflicting occurrences.
Its directional quality view contains 38,179,542 endpoints; October contributes
10,300,108. These are source-record counts, not measured unmet demand or
forecasting accuracy.

October's independent directional ledger records 4,582 missing departure-station
IDs and 15,608 missing arrival-station IDs. Raw-ID/time candidates are 5,145,472
departures and 5,134,446 arrivals. Nonempty IDs remain historically unverified;
production eligibility remains NULL and replay eligibility remains false.
Quality is read from the same pinned all-occurrence object, not a second permanent
arrival/departure copy. Trip-level canonical status is not historical station
validity or a substitute for independent endpoint eligibility.

## Observed phase costs

| Operation | Seconds |
| --- | ---: |
| Parent authentication | 17.069 |
| Acquisition | 716.005 |
| Member byte integrity | 6.621 |
| Source parsing and durable object/proof | 594.999 |
| Logical ordering/provenance descriptor | 96.377 |
| Identity construction and independent verification | 3,522.707 |
| Exact endpoint/outcome/affected-parent reconciliation | 350.947 |
| Candidate cache authentication | 19.303 |
| Public cache authentication | 8.752 |

The authentic worker's end-to-end runtime was 5,373.207 seconds (89.55 minutes),
including launch/reservation overhead. The whole goal also charges implementation,
tests, diagnosis, cleanup and handoff against the original 14,400-second grant.
The initial 1,800-second identity estimate was too low; its measured combined
identity/verification phase is used for future planning instead.

Sampled processing peak RSS was 335,417,344 bytes. Peak total Stage 1 logical
file bytes were 21,504,489,292; peak new pilot-owned data across the workspace
and raw location were 2,851,147,099 bytes. Companion code/document bytes are
measured conservatively in the private closeout evidence, inside existing
headroom. Minimum observed free disk was 126,666,305,536 bytes and available RAM
6,725,451,776 bytes. File lengths and sampled RSS/free space are telemetry, not
claims of exact NTFS allocation or continuous byte-level observation.

Source reservations were 5,156,000, including unused EOF/batch reservations.
Inherited debt remains 22,516,000; cumulative reservations are **27,672,000**.
There were no refunds, counter resets, additional real CSV parses or replacement
identity builds. All original resource ceilings remain unchanged.

## Implementation and validation

- `src/v2/data/acquire.py`: bounded, strong-ETag transfer, authenticated prefix
  recovery, pinned final bytes and refusal of unanchored or mismatched files.
- `src/v2/data/fresh.py`: member byte admission, bounded parse-once Parquet,
  immediate EOF/source proofs and exact new-month/affected-parent reconciliation.
- `src/v2/data/collections.py`: bind independent partition proofs to the actual
  engine wrapper; relevant changes invalidate proofs, not unaffected parsed data.
- `scripts/stage1_october.py`: fixed prospective grant, all-path raw accounting,
  durable reservations, closeout reserve and recoverable accepted-state finalization.
- `scripts/stage1_october_cleanup.py`: registered-file planning, exact existing
  Windows-handle deletion, source-cache probes and preserved versioned receipts.

Runtime code was frozen before execution. The fresh-context review's two
Important findings were reproduced and fixed: a missing UTC-helper cache
dependency, and an interrupted-finalization fast path. Synthetic fixtures also
cover out-of-order admission, late conflicts, unchanged old-generation reads,
independent endpoints, resource refusal and abrupt source-proof recovery.

Fresh broad commands:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/october_202410_1/tests/all-current
# 223 passed in 294.42 seconds.
.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/october_202410_1/tests/v1-final
# 113 passed in 20.70 seconds.
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_october_cleanup.py tests/v2/test_cleanup.py -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/october_202410_1/tests/cleanup-scope-green
# 19 passed in 1.51 seconds; includes later operator regressions and overlaps the broad suite.
```

The authentic launch wrapper verified frozen hashes and inherited accounting,
recorded its process identity, then called `scripts.stage1_october.execute()`.
Its private `launch-001.json`, `executed-code-v1.json` and operation receipts
preserve the actual execution lineage. Do not rerun the completed worker.
The post-cleanup probe command was
`.venv-v2/Scripts/python.exe -B -m data.v2.stage1.october_202410_1.executed.closeout_probe`.
It authenticated all four pinned generations and exercised each monthly reader's
prefix; it did not repeat a full-history row scan.

## Cleanup and preservation

The first cleanup scan safely deleted zero files because scope-directory
descriptors were overclassified as inputs. Its receipt and frozen code remain
unchanged. A regression reproduced that error; revision 2 distinguishes discovery
roots/workspace descriptors from real dependencies while preserving explicit
file and required-directory inputs.

Revision 2 permanently removed **1,380 prospectively registered synthetic bulk
files / 22,391,541 bytes**. They are reproducible test outputs, not Citi Bike raw
archives or accepted data. Exact intent/outcome records reconcile; post-cleanup
parsed-cache and public-reader authentication passed with zero new source rows.
Unknown, unregistered and non-allowlisted files, nested junctions, JSON evidence,
code and accounting were retained. All accepted real objects and raw archives
remain intact. No old April–June workspace or protected June spill was released.

Private evidence is under `data/v2/stage1/october_202410_1/`, particularly
`source_proof.json`, `verification.json`, `reconciliation.json`, `result.json`,
`cleanup_result.json` (initial zero-deletion receipt), `cleanup2_result.json`,
`cleanup2_events.jsonl` and `post_cleanup_verification.json`.

## Changed files

Existing files intentionally updated:

- `src/v2/data/collections.py`
- `tests/v2/test_identity_verification.py`
- `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`
- `docs/adr/0010-source-once-logical-collections.md`
- `docs/PROJECT_STATUS.md`
- `docs/HANDOFF.md`
- `docs/VERIFICATION_LOG.md`
- `docs/STAGE1_RETENTION_POLICY_PROPOSAL.md`
- `artifacts/v2/ingest/stage1_verdict.json`
- `artifacts/v2/ingest/remaining21_execution_plan.md` (historical-scope annotation)

New source/tests: `src/v2/data/acquire.py`, `src/v2/data/fresh.py`,
`scripts/stage1_october.py`, `scripts/stage1_october_cleanup.py`,
`tests/v2/test_acquire.py`, `tests/v2/test_fresh.py`,
`tests/v2/test_october_guard.py` and `tests/v2/test_october_cleanup.py`.
New public evidence/proposals: `october_authorization_v1.json`, this report,
`october_queue_inventory.json`, `october_pilot_validation.json` and
`remaining20_execution_plan.md` under `artifacts/v2/ingest/`.
New private data/evidence are confined to the new raw ZIP and the October
workspace. Exact deleted synthetic paths are in its cleanup journal.

Pre-change fingerprints covered 275 non-secret files: 265 remain byte-identical,
ten are the intentional updates above, and none is missing. The environment
example was excluded from the initial secret-safe fingerprint, not newly created.
No original V1 code/metrics, dependency files or CI workflows were changed.

Execution rulings: reused the owner's existing checkout instead of creating a
worktree or mutating Git; kept originals together in `data/raw/` with explicit
external-path accounting; retained unregistered scratch instead of broadening
ownership retroactively. The trade-off is retained non-disposable/unknown fixtures
and reliance on preservation fingerprints rather than checkout isolation.

## Qualifications and next action

`NY_WALL_PROVISIONAL_V1` remains OWNER_APPROVED_PROVISIONAL, never provider
confirmed. Provider-published checksum and independent published member-list
evidence remain NOT_VERIFIED. Local hashes/CRC and observed official HTTP metadata
must not be relabelled as provider checksums. Historical station validity and
calendar-window completeness remain NOT_VERIFIED; no production labels, features,
models or simulation were built. Raw/private artifacts remain Git-ignored.

The active inventory is `october_queue_inventory.json`; the next proposal is
`remaining20_execution_plan.md`. No remaining-month acquisition or execution is
authorized by this pilot. Stages 0–8 and V1 history, code and metrics remain intact.
The branch remains `stage/0-admission`, HEAD
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`, with changes unstaged/uncommitted.

Deferred minor: a crash between prefix fsync and its checkpoint replacement fails
closed instead of silently truncating/reconciling unanchored bytes. Inspect that
evidence if it ever occurs; this pilot had one authenticated timeout/resume and
no such prefix-checkpoint crash.
