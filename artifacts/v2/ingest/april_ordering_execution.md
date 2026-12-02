# April source-once ordering correction and pilot acceptance

Date: 2026-10-23. Outcome: **APRIL SOURCE-ONCE PILOT PASS**, SOURCE_SNAPSHOT_ONLY.
Stage 0 remains CONDITIONAL_PASS; Stage 1 remains IN_PROGRESS; Stage 2 is not started.

## Implemented correction and boundaries

`collections.prepare_reader` authenticates the source object and proves exact
ordinal coverage before identity allocation. It does not infer completeness from
min/max statistics. Small groups are checked for exact consecutive unique ordinals;
their proved ranges are then ordered and checked for non-overlap and complete
coverage. A bounded Arrow sort restores only logical order; source values,
record indices, member provenance and duplicate representatives are unchanged.

Groups are limited to 100,000 rows and 256 MiB declared uncompressed bytes. If
groups overlap, lack suitable boundaries or exceed those bounds, the fallback
uses 65,536-ordinal windows with an explicit output limit, existing 512-MB DuckDB
memory and 1-GiB spill limits. Missing/duplicate ordinals fail closed. No unbounded
whole-history sort or new dependency was introduced. Member and canonical-field
reconciliation still run independently; ordering cannot excuse invalid provenance.

The descriptor is durably pinned in a new source-proof envelope and collection
manifest before identity construction. Identity construction and all logical
projection readers use that same descriptor. Parsed object/cache identity is not
invalidated by a logical-reader-only change; dependent collection manifests bind
the reader pin. Original snapshots and source byte hashes remain unchanged.

`april_pilot.PilotGuard` meters both pilot namespaces together. The new
`--ordered-rebuild` scope checks separate owner authority, inherited debt, failed
artifact pins and original limits. It does not create another 5-GiB allowance or
another clock. The old failed identity and all receipts remain in pilot 1.

## Executed checks

Regression fixtures cover within-group shuffles, reordered groups and permutations
crossing group boundaries; missing/duplicate ordinals; bad member provenance;
reservation refusal; old-generation decisions after late conflicts; exact logical
projections and cache hits. Actual subprocess `os._exit` checks cover the reader
descriptor, identity descriptor, verification and manifest boundaries, plus a
partial identity. An uncheckpointed identity still cannot be rebuilt silently.

Commands ran under an aggregate parent/child resource watchdog, with fresh retained
fixture directories under pilot 2:

- `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_logical_ordering.py -q -p no:cacheprovider --tb=short`: 9 expected red failures before implementation.
- Focused ordering/pilot/collection tests: **39 passed**. Five deprecation warnings
  were addressed before the full run by using the installed bounded Arrow reader.
- `.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/source_once_april_pilot_2/synthetic-003`: **157 passed**, 154.03 pytest seconds.
- `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/source_once_april_pilot_2/synthetic-004`: **113 passed**, 27.86 pytest seconds.

These are separate existing compatible environments, not a claim that bare pytest
passes in either environment with every dependency. Nothing was installed.
Continuation tests' sampled aggregate peak RSS was 568,934,400 bytes. Historical
synthetic RSS from the earlier scope remains NOT_VERIFIED, not retroactively filled.

## Authentic execution

Executed once:

```text
.venv-v2/Scripts/python.exe -B -X faulthandler -m src.v2.data.april_pilot --execute-approved-april-pilot --ordered-rebuild
```

Session 93020 exited 0. The accepted manifest is
`data/v2/stage1/source_once_april_pilot_2/accepted/manifest.json`, SHA-256
`1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06`.
Both library receipt and budget gate are COMPLETE. No resource stop exists.

The real reader used 59 proved row-group ranges for all **3,860,371** occurrences.
Its source object is April's original 574,769,577-byte canonical Parquet, referenced
in place. Exactly one additional initial identity build ran. The old failed
8,581,120-byte SQLite file remains unchanged; the completed new identity is
448,479,232 bytes, below its 1-GiB allocation.

Independent identity reconciliation passed for 3,860,371 IDs. Exact comparisons
checked every field in canonical, occurrence and directional-quality projections,
using 236 durable ranges and multiset differences in both directions:

- Canonical and occurrences: **3,860,371 each**.
- Quality: **7,720,742**; quarantine: **0**.
- Missing station assignments retained: departures **1,939**, arrivals **10,498**.
- Original ordered logical digest matches:
  `2a4c531a1a9bdf9e1cd731c499332a1570309d95e1ae206b0eb45ea974eac0e3`.

Original-output preservation, fresh candidate authentication and a real public
cache hit all passed. The cache hit returned the identical manifest without
source decoding, new reservations or identity construction. No authentic Parquet
object was copied. Synthetic cross-month fixtures, not April alone, establish
the tested duplicate/conflict and old-generation behavior.

## Exact phase timings

| Phase | Seconds |
| --- | ---: |
| Legacy-proof bridge | 16.33825610007625 |
| Validated reader descriptor | 30.49029469990637 |
| Identity generation and independent verification | 3706.2950000999263 |
| Exact logical equivalence | 2020.0114833000116 |
| Candidate cache authentication | 14.913203099975362 |
| Original output preservation | 12.503889600047842 |
| Public zero-reparse cache hit | 22.51526329992339 |

The declared identity phase combines construction and independent verification;
separate exact subphase clocks were not instrumented. Do not invent that split.
New run closure clock: **5,825.9692972999765 seconds**, including startup and
checkpoint/accounting overhead outside the named phases.

## Accounting and footprint

All inherited failures and the full original 600-second synthetic reservation
remain charged. Synthetic actual time was reconciled upward to
**465.4419126999924 seconds**, using the larger command/guard lifetime per
continuation run, including receipt startup I/O. This does not charge the reserved
600 seconds twice. The old initial synthetic RSS gap remains historical.

Authentic cumulative attempt closure: **6,024.356462600059 seconds**, including
the inherited 198.38716160005424 seconds. A further **20 seconds** was reserved
without refund for post-acceptance preservation and handoff checks. Therefore:

- Pilot grant charge: **6,644.356462600059 / 7,200 seconds**.
- Stage 1 cumulative charge: **28,817.628142999834 seconds**.
- Source reservations: **22,516,000**, unchanged; CSV rows/downloads/new reservations: **0**.
- Unused **555.6435373999411 seconds** is not authority for another build or month.

Sampled authentic aggregate RSS peak: **965,898,240 bytes** (limit 2 GiB).
Shared old/new pilot peak: **1,158,365,353 bytes** (limit 5 GiB); temporary peak:
**22,652,610 bytes**. Retained shared pilot files after execution:
**1,137,376,741 bytes**; Stage 1 retained **17,365,505,779 bytes**. Cumulative
additional storage: **14,241,970,219 bytes**, against the original 3,123,535,560-byte
baseline. The sampled Stage 1 peak was **17,386,495,113 bytes**. All fit the original
21/18-GiB caps. Free disk stayed above 121 GB and available RAM above 7.7 GB.
Final small receipts add a few KiB; the final validation inventory is authoritative.
Sizes are logical file bytes; sampled peaks are not exact filesystem allocation
or instantaneous hardware guarantees. No cleanup was used to make the run fit.

The twenty-second final check reservation is recorded before checking. Preservation
checks took 1.9222889 seconds; the remaining reservation is retained for final
consistency checks, without refund. The final acceptance clock uses the maximum
attempt closure, not the earlier budget value written before the public cache check.

## Preservation and handoff

All 399 original Stage 1 metadata records, seven failed-pilot pins and 17 failed-
pilot top-level metadata records matched. Frozen code and phase-proof hashes
matched. The engine also authenticated all four original April outputs and the
accepted April/May/June receipt pins. No worker or writer lock remains. Branch/HEAD:
`stage/0-admission` / `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; index empty.
Preexisting dirty work is preserved. No Git mutation, dependency change,
PostgreSQL write, raw-data publication or Stage 2 occurred.

This is not full Stage 1 PASS, calendar completeness, historical station validity
or demonstrated forecasting skill. Timestamp interpretation remains
OWNER_APPROVED_PROVISIONAL, provider_timezone_verified=false. Production endpoint
eligibility stays NULL; linked-trip replay remains separately restricted.

See `april_ordering_closure.json` for machine-readable evidence and
`april_ordering_followon_proposal.md` for measured-cost May/June proposals.
Do not execute May/June or the remaining 21 months without separate authority.
