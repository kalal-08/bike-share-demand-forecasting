# Stage 5 completion

**PASS_RESEARCH_SCOPE. Stage 6 has not started.**

All three approved batches are complete. Batch 3 reused the February event cache and exact pilot result, ran 11 additional cases and verified all 12 through the normal accepted reader. No source extraction, new identity queries, model work or Git mutations occurred.

## Sensitivity outcomes

| Capacity | Initial stock per node | Tie order | Synthetic rental rejections | Synthetic full-dock returns |
|---|---|---|---|---|
| 10 | 2 | RETURNS_FIRST | 77 | 60 |
| 10 | 2 | DEPARTURES_FIRST | 77 | 60 |
| 10 | 5 | RETURNS_FIRST | 71 | 63 |
| 10 | 5 | DEPARTURES_FIRST | 71 | 63 |
| 10 | 7 | RETURNS_FIRST | 69 | 67 |
| 10 | 7 | DEPARTURES_FIRST | 69 | 67 |
| 20 | 5 | RETURNS_FIRST | 39 | 32 |
| 20 | 5 | DEPARTURES_FIRST | 39 | 32 |
| 20 | 10 | RETURNS_FIRST | 36 | 44 |
| 20 | 10 | DEPARTURES_FIRST | 36 | 44 |
| 20 | 15 | RETURNS_FIRST | 36 | 59 |
| 20 | 15 | DEPARTURES_FIRST | 36 | 59 |

Both tie rules produced equal aggregate outcomes in this particular window; this does not establish that tie ordering never matters. The synthetic adversarial tie fixture demonstrates the engine distinction. No configuration was selected using these outcomes.

## Acceptance evidence

Each case retained the same 1,045 scoped records, 1,043 eligible linked trips and 1,055 offered events. All cases had zero independent conservation/capacity violations. Pre-origin arrivals remain excluded at 1/522 (0.1916%); the unresolved linked endpoint remains excluded. Source-wide missing-ID flags stay separate. The February source was scanned once in Batch 2; no source reads occurred in Batch 3.

The 24-month audit is metadata-only. Replay covers one February source subset. Physical historical identity, complete contributing-archive/calendar coverage and provider-confirmed timezone remain unverified. Stocks, capacities and service outcomes are synthetic; these results do not measure actual stockouts, unmet demand or operator performance.

The owner accepted both toy traces. Reused 37 Batch 1 tests, 13 Batch 2 adapter/publication checks and the subsequent eight-check guard run. New sensitivity/cleanup tests: five passed in 1.79 seconds. The fresh final review found no execution-blocking issue; it noted that generic alternate-base support is out of scope. The actual accepted capacity20/stock10/primary base was explicitly checked before launch.

## Resources and cleanup

Cached Batch 3 execution took 8.595 seconds. Observed peak RSS was 140,017,664 bytes; active-workspace peak was 36,810,338 bytes. Closeout uses a separately activated 900-second slice; its receipt records final elapsed time and cumulative counters. All historical failures and the Batch 2 guard recovery charges remain preserved.
Cleanup deleted 1412 generated synthetic scratch files, reclaiming 1,630,225.0 bytes. Exact file hashes/paths and results are retained locally. No source, cache, accepted result, proof anchor, executed revision, active helper or source/test code was deleted. Reparse-point fixture links were retained without following or deleting them. The initial cleanup refusal and charges remain recorded. Three focused cleanup recovery tests passed. The accepted reader passed again after cleanup.

See `stage5_verdict.json`, `completion_receipt.json`, `cleanup_report.json` and `stage6_readiness.md`. Stage 6 needs its own kickoff and numeric grant; no further Stage 5 rework is currently required.
