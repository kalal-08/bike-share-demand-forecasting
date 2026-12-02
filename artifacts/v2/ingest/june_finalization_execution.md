# June checkpoint finalization — 2026-10-22

## Scope and authority

The owner approved up to 4,800 additional June-only processing seconds, zero source
CSV rows/downloads and unchanged physical limits. Separate frozen grant:
`june_finalization_authorization.json`. Prior June charge remains
3,600.1882486999966 seconds; amended ceiling 8,400.188248699997 seconds. Reservations
remain 5,390,000 June and 22,516,000 cumulative, with zero new reservations.

Preserve accepted April/May, original June source/partial output, stale lock,
resource-stop record and failed accounting. The new output version is
`data/v2/stage1/june_finalize_1`. Its disk plus all original June files share the
unchanged 8-GiB June cap. RSS remains 2 GiB, retained Stage 1 disk 18 GiB,
combined new disk 14 GiB and free-disk reserve 10 GiB. No other month or Stage 2.

Branch/HEAD remain `stage/0-admission` /
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`. Pre-edit code/document backups are
in ignored `data/v2/stage1/checkpoint-20261022-june-finalization/`. No Git mutation.

## Implementation and synthetic proof

- Reuse the durable source checkpoint and original transformation recipe. A pinned
  backup authenticates the actual June parser; no CSV decoder is called.
- Prove the existing SQLite identity ledger read-only against every canonical
  input using 32 independent bounded aggregations. Check first occurrence,
  first-content hash, total occurrences, conflict flag and complete ID population.
  Do not trust the ledger merely because it survived.
- Reuse the existing finalization algorithm in a new output prefix. A bounded
  16,384-row batch changes physical Parquet grouping, not values or target logic.
  Default callers retain 4,096 rows. Preserve partial files rather than append to
  unproven/unclosed Parquet. Both versions stay inside the physical cap.
- Durably pin source, identity, finalization and typed-verification phases before
  later authentication/cache/publication. No acceptance before the private cache
  verification and atomic manifest marker.

Initial synthetic tests failed for the missing recovery implementation. After
implementation, 10 focused tests passed, including damaged ledger values/extra
IDs, changed source bytes, cache failure, preservation and zero-CSV recovery.
The final focused rerun passed in 13.86s. Whole V2 suite: 105 passed in 67.55s.
Prior/V1 suite: 113 passed in 10.53s in its existing separate environment.

Commands:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_june_finalize.py -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short
.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short
git diff --check
```

The fresh bare `.venv-v2` suite still fails collection in `tests/test_load_trips.py`
because `dotenv` is absent there. No dependency change or silent omission.
Diff checking passed with pre-existing Stage 0 line-ending warnings only.

Synthetic 20,000-row finalization: 4,096-row batches took 1.193690s and wrote
2,188,736 bytes; 16,384-row batches took 1.205987s and wrote 2,174,209 bytes.
Every field, row count and logical digest matched. This shows slightly smaller
files, not a demonstrated speedup or proof of full-size disk/runtime sufficiency.
Preparation used no authentic source rows; synthetic test time is separate from
the new real-processing clock and never refunds earlier accounting.

## Guarded execution

```powershell
.venv-v2/Scripts/python.exe -B -m src.v2.data.june_finalize --execute-approved-june-finalization
```

Session 71318 is terminal, reported exit 1. No source worker remains. The watchdog
stopped during typed verification at the June disk boundary, not the time limit.
June remains **BLOCKED_DISK_UNACCEPTED**. Separate terminal evidence:
`june_finalization_closure.json`. No further authentic-data processing occurred.

## Measured operation costs and proof status

| Operation | Seconds | Result |
| --- | ---: | --- |
| Checkpoint/recipe/source and preserved-byte authentication | 19.918805 | PASS, durable proof |
| Independent identity-ledger authentication | 493.694272 | PASS, durable proof |
| Complete cross-month finalization/output writes | 1,199.939312 | PASS, durable metrics |
| Output-file SHA-256 calculation | 5.522136 | Returned; hash descriptor not durably saved |
| Typed verification | Interrupted | Disk boundary; no completed proof |
| Post-verification preservation authentication | Not run | Pending |
| Private zero-reparse cache check | Not run | Pending |
| Accepted-manifest publication | Not run | Pending |

Extension charge: **1,737.8410190999275 / 4,800 seconds**. Unused:
**3,062.1589809000725 seconds**. Cumulative June charge:
**5,338.029267799924 seconds**, preserving the previous failed charge. Cumulative
Stage 1 charge: **16,125.308953799773 seconds**. Reservations remain 5,390,000
June / 22,516,000 cumulative; additional CSV rows and reservations are zero.

The identity proof independently reconciled 13,939,717 nonmissing ride-ID
occurrences, 13,939,205 distinct IDs and 29 conflicting IDs. Finalization reported
13,939,717 occurrences = 13,939,176 canonical + 483 exact duplicates + 58 conflicting
occurrences. All 29 conflicting IDs' variants were excluded. These are durable
finalizer results, not completed independent typed verification or admission.

Finalizer-reported endpoint denominators are 13,939,717 per direction. Missing
station assignments: departures 7,535; arrivals 36,258. Nonempty assignments remain
historically unverified, production eligibility NULL and replay FALSE. Both
directions report unambiguous timestamps. Historical station identity and calendar
completeness remain NOT_VERIFIED. No provider timezone confirmation is asserted.

## Exact resource boundary, including overshoot

New complete Parquet outputs: **4,157,528,764 bytes**. Preserved old June plus new
outputs nearly consumed the 8-GiB cap before verifier spill. DuckDB retained
**347,668,480 bytes** of scratch across six spill files. The stop reason is
`additional scratch/output disk ceiling`.

- Approved June disk cap: **8,589,934,592 bytes**.
- Sampled peak: **8,623,626,859 bytes**, an observed **33,692,267-byte / 32.13-MiB**
  overshoot. Post-stop retained footprint: **8,629,132,249 bytes**, a known
  **39,197,657-byte / 37.38-MiB** overshoot.
- Current total retained Stage 1 disk: **16,031,907,680 bytes**, below the separate
  18-GiB total cap. This current footprint is not a measured total-disk peak.
- Peak process-tree RSS: **1,773,645,824 bytes**, below 2 GiB. Minimum available RAM:
  **8,692,932,608 bytes**. Minimum free disk: **116,249,206,784 bytes**.

The machine did not run out of disk. The configured monthly working-set cap was
insufficient for preserved old outputs + the new complete version + verifier
scratch. The asynchronous 100-ms watchdog observed the burst after the byte limit;
strict disk-limit compliance cannot be claimed. Worst-case spill capacity was not
reserved before launching typed verification. This is a resource-planning and
enforcement limitation, not a demonstrated source mismatch. No cap was silently
raised or charge refunded. Retained files and actual overshoot remain recorded.

The exact spilling SQL statement was not durably profiled. Global distinct/provenance
aggregations in the typed verifier are a plausible cause; that is an inference,
not proof of a particular query. Future verification should use exact bounded
aggregations and allocator-enforced scratch reservations rather than relying only
on sampled disk checks. The 1-GiB configured DuckDB spill maximum must fit within
the remaining physical allowance before such a phase starts.

## Recovery evidence and limitations

Original receipts, accepted April/May small manifest pins, frozen executed-code
pins and source/identity/finalization checkpoint hashes match. Source/parent bytes
were authenticated at the start; large post-run preservation authentication was
not reached. The code opened old source and identity state read-only, and no file
was deleted. All raw/private data, failed outputs, locks and spill files remain local.

The finalization metrics are anchored, but the in-memory output-file hash list was
not saved before typed verification. Do not invent that missing descriptor or
silently assume the current files still match it. A continuation must earn the
missing output correspondence from the authenticated inputs, reuse valid source/
identity/finalization proofs, and persist an output descriptor BEFORE another
expensive verification phase. No CSV reparse or complete finalization rebuild is
automatically necessary; reuse must be justified, not assumed.

## Handoff and further authority

Stop at the approved physical boundary. No candidate/accepted June manifest exists.
Stage 0 stays CONDITIONAL_PASS; Stage 1 IN_PROGRESS; April/May accepted source-only
snapshots; June BLOCKED_DISK; Stage 2 NOT_STARTED. The 24-month inventory still has
three cached original archives and 21 required; those months were not started.

The next practical decision is a June-only working-set amendment, proposed
**8 -> 10 GiB**, preserving the overall 18-GiB retained and 14-GiB additional caps,
all failed files and the existing **3,062.1589809000725 unused seconds**. No extra
time or rows are proposed. Ten GiB is practical headroom, not a proven minimum:
known retained June bytes plus a fresh 1-GiB spill allowance and bounded comparison
scratch no longer fit in the old 8-GiB envelope. No such amendment is applied here.
See `remaining21_budget_proposal.md` for the distinct full-history storage decision.

Changed implementation: `src/v2/data/june_finalize.py` (new),
`src/v2/data/reconcile.py` (bounded batch option), and
`tests/v2/test_june_finalize.py` (new). Status/handoff/verification/source-inventory
evidence and master-plan execution status are updated; scientific contracts and
Stages 0–8 are unchanged. No downloads, dependencies, training, PostgreSQL writes,
Git mutations or Stage 2. No third-party raw data is added to public artifacts.

Exact documentation/evidence files modified: `docs/HANDOFF.md`,
`docs/PROJECT_STATUS.md`, `docs/VERIFICATION_LOG.md`, `docs/STAGE1_INGESTION.md`,
`docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`,
`artifacts/v2/ingest/stage1_verdict.json`, `artifacts/v2/ingest/source_inventory.json`.
New public evidence: `june_finalization_authorization.json`, this report,
`june_finalization_closure.json`, `remaining21_budget_proposal.md`. Private backups,
proofs, complete-but-unaccepted outputs and spill files remain Git-ignored. No
existing file was deleted.

Final synthetic regression commands after the stopped run passed **105 V2 tests
in 77.31s** and **113 prior/V1 tests in 11.65s**, in their separate existing
environments. The known bare V2 `dotenv` collection failure is recorded above;
it was not fixed by installing anything. Final checks confirmed frozen code,
all pinned original/terminal small receipts, 24 unique inventory months (3 cached,
21 required), no June accepted marker and no worker. No large source/output file
was rescanned after the boundary. Diff checking passed with the pre-existing
Stage 0 line-ending warnings. Branch/HEAD unchanged and index empty.
