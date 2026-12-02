# Source-once follow-on scopes — proposal only, 2026-10-23

Historical proposal retained. The subsequently authorized April ordering correction
and additional build passed. Current measured-cost May/June proposal is
`april_ordering_followon_proposal.md`; its 4/6-hour estimates supersede the timing
estimates below, but grant no execution authority. Original failures remain in
`april_source_once_pilot_report.md` and `april_source_once_result.json`.

## Earlier proposal before the ordering correction

No batch below is authorized by this document. The April pilot is BLOCKED; its
partial costs cannot establish end-to-end monthly throughput or a 21-month PASS.
Keep Stages 0–8 and scientific contracts unchanged. Preserve every old artifact.

## 1. Minimum prerequisite: April ordering correction

Reproduce a physically shuffled but logically complete Parquet row group in a
small synthetic fixture. Require identical pinned logical projections without
changing occurrence identities. Include missing/duplicate ordinals, row-group
boundary permutations, memory refusal, abrupt interruption and recovery tests.
Only then select the smallest bounded logical-order reader using existing
Parquet/DuckDB helpers. Do not remove ordinal/member reconciliation or introduce
an unbounded global sort to make a check pass.

The source-once library's physical-order assumption is incompatible with the
observed accepted object. Correct that assumption; do not alter raw records or
claim the accepted snapshot is corrupt. Before allocation, validate that the
adapted read contract can be satisfied and persist its descriptor.

Required owner scope: one additional initial identity build after preserving the
uncheckpointed 8,581,120-byte output and all receipts. No additional time or disk
is proposed yet: at the current closure, **6,401.612838399946 seconds** remain in
the original grant, including any additional synthetic tests; retain its full
600-second synthetic reservation and maximum actual synthetic allowance.
All old/new pilot files must jointly fit 5 GiB; original 21/18-GiB aggregate caps,
2-GiB RSS, 1-GiB SQLite, 2-GiB rollback, 1-GiB spill and RAM/free-space reserves
stay unchanged. Refuse preflight if the declared worst-case sum no longer fits.
Unused seconds alone do not authorize another initial build.

## 2. Separately bounded May/June integration, after April passes

First authenticate complete all-occurrence objects and original transformation
lineage for each month. The later collection's reduced canonical partition is not
an all-occurrence object. Sparse occurrence metadata alone cannot recover full
raw JSON for excluded conflicts; do not invent that data or assume staging files
have finalized member provenance. If no complete supported retained object exists,
stop and propose the smallest explicit recovery scope instead of parsing CSVs.

Illustrative safety ceilings, **not measured fit or execution approval**:

| Batch | Source rows/downloads | Total clock including verification/recovery | Identity / rollback / spill | New disk including failures |
| --- | --- | ---: | --- | ---: |
| May integration | 0 / 0 | 10,800 seconds | 1.5 / 3 / 1 GiB | 8 GiB |
| June integration | 0 / 0 | 14,400 seconds | 2 / 4 / 1 GiB | 10 GiB |

Potential combined grant: 25,200 seconds, 18 GiB cumulative additional integration
disk, 2 GiB aggregate RSS, 10 GiB free disk, 1 GiB available RAM before each launch
and 512 MiB during processing. Proposed total retained Stage 1 **36 GiB** and
additional **34 GiB** against the original 3,123,535,560-byte baseline would include
all April pilot files and old snapshots. These are deliberately conservative
proposed ceilings, not requests to preallocate or spend all of them. Recalculate
from a successful April run and authenticated object sizes before approval.

Keep separate per-month clocks, linked cumulative debt and zero-source-row
receipts. May must pass before June; an eventual combined approval may permit
routine continuation without a new monthly confirmation. Pin each identity delta
to its parent collection, retaining established duplicate representatives. Compare
each final logical collection against the independently accepted legacy outputs,
including every late conflicting variant, not merely new-month canonical counts.
Authenticate a zero-reparse cache hit and atomic publication for each generation.

The observed identity prefix processed 73,728 committed records in a 36.073-second
failed phase, approximately 2,044 records/second. This is only a prefix observation:
it omits complete index growth, independent verification, logical comparisons,
parent lookups, cache and publication. It is not sufficient to validate the caps.
Replace these provisional numbers with measured end-to-end phase costs after
April, and again after May before activating June if a revised grant is needed.

## 3. Remaining 21 months, not ready for execution

Reuse `source_inventory.json`: exactly 24 target months, three cached and 21 still
required. The recorded missing ZIP payload is **15,253,342,419 bytes**; this is old
metadata, not refreshed official availability. No network requests were made for
this pilot. No raw data or row-level private ledger is approved for publication.

Use one bounded rolling download queue, at most one active month plus one queued
archive, not 21 simultaneous transfers. Authenticate resumptions and retain
source-byte identity. Raw download/storage caps are separate from processed data.
Process each month's all-occurrence object once; publish immutable generation
deltas without copying the accumulated history. Keep all readers manifest-bound.

Earlier planning tiers remain provisional: typical month up to 6M reservations /
2 hours, large month up to 10M / 4 hours, final full-window verification 10 hours;
at most 210M additional / 232,516,000 cumulative reservations and 94 hours for
the upper tier. These tiers are **not yet approved or calibrated**. Include EOF
and failed reservation debt. The 94 hours exclude separately accounted cached
integration/pilot work. Do not derive row counts from ZIP byte sizes.

Likewise, 80 GiB retained Stage 1, 20 GiB raw growth and an 8-GiB active month
remain planning envelopes, not proven storage fit. Count old snapshots, failed
objects, new monthly objects/deltas and maximum concurrent scratch once each;
show migration coexistence and the 10-GiB free reserve. Retention or cleanup may
not be used to conceal a resource overrun. No deletion is currently authorized.

Before queue approval, require successful April plus May/June integration,
measured phase costs and temporary peaks, a supported live-ingestion-to-immutable-
object interface, current source availability, and a disk projection with at least
25% explicit time/recovery headroom. A consolidated approval can cover routine
monthly work within exact tiers, but not integrity failures or contract changes.
No further acquisition, cleanup, training, PostgreSQL, Git mutation or Stage 2
is authorized by any proposed number here.
