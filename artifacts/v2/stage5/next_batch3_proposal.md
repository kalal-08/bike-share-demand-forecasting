> Historical proposal: executed and closed on 2026-11-06. See completion_report.md and completion_receipt.json; this text is not active execution authority.

# Stage 5 Batch 3 measured feasibility

Proposal only. Batch 3 and Stage 6 have not started.

Reuse the immutable February cache (3,524,839 bytes; 1,045 scoped input occurrences, 1,043 admitted trips, 1,055 offered events). No source extraction or new identity queries are needed. Read `batch2_closure.json` for pins and full limitations.

## Fixed cases

Use capacities 10 and 20, initial-stock fractions 0.25/0.50/0.75 with integer floor rounding, both tie orders, seed 42 and the same three nodes/origin. This is 12 cases total. Reuse the accepted capacity20/stock10/RETURNS_FIRST result; at most 11 new replays. Freeze the full case list before evaluating it. No outcomes-based selection, new dates or new nodes.

## Existing proposed ceilings to activate separately

- Cached execution: 900 continuous seconds; closeout: a separate 900-second slice.
- Aggregate RSS: 2 GiB; cumulative Stage 5 disk: 4 GiB; minimum free disk: 10 GiB.
- Available RAM: 1 GiB before, 512 MiB during. Native memory/spill: 512 MiB/1 GiB if used.
- Source rows/bytes and new identity queries/probes: zero.
- Cache input reads: at most 1,000,000 rows/512 MiB; authentication: 2 GiB; derived rows: 4,000,000; outcome rows: 1,200,000.

A conservative 12-case read/rebuild envelope is 12,540 input rows and 12,660 outcome rows. The cache is small enough to authenticate once and retain/reuse its parsed input. Forecast-free planning remains separate from evaluation data. The pilot's event publication took 0.285s; replay plus independent validation took 0.673s; cache acceptance took 0.230s. Eleven times their sum is about 13.1s. This is an extrapolation, not a guarantee: budget roughly 1-5 minutes for cached cases and focused checks, plus 5-15 minutes for gate review/cleanup/handoff. The existing 900+900-second slices look sufficient; stop if measured work cannot fit.

Retained Stage 5 local disk is currently 9,534,832 bytes, including failed preparation and recovery evidence. Reserve an additional 128 MiB for cached results/logs/closeout coexistence inside the 4-GiB total; the estimate is conservative, not a new grant or guaranteed peak. No whole-history copies are needed.

## Acceptance and cleanup

Require exact per-case reconciliation, independent event-level conservation/capacity checks, no ghost returns, reproducibility, normal accepted-reader/cache behavior and all canonical Section J/C8 gates. Reuse owner acceptance of both traces and valid Batch 1/2 evidence. Do not rerun completed extraction, lookup or training. Report simulated outcomes only, not observed station failures or all-month replay.

Only after Stage 5 acceptance, perform the existing exact-path dependency/ownership cleanup review. Preserve this event cache for Stage 6, accepted results, proof anchors, authorizations, failed charges and executed revisions. Delete only explicitly authorized disposable Stage 5 scratch; zero deletions is valid. No Stage 4 DB/WAL removal. Stage 6 remains excluded.
