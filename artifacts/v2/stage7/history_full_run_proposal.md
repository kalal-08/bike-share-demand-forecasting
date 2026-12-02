# Stage 7 all-station history and Explore full-run proposal

Status **FULL_RUN_COMPLETE_FOR_LOCAL_REVIEW**. The November and full-run grants are closed. The limits and planning estimates below are retained as originally proposed. See [local closeout](explore_local_closeout.md) for executed results.

## Measured pilot

The owner-approved runner completed one November ledger read in 16.18 seconds. Its receipt and budget agree on `PASS_LEDGER_PILOT_ONLY`. Exact cohort counts and masks matched in both directions. The all-ID reducer found 5,391,612 countable out-of-cohort endpoints and a non-cohort example with 254 endpoints. The 1,549,165 sparse count rows and 4,676 mask rows occupy 5,367,043 bytes. Pilot inputs were 6,834,104 ledger rows, 859,191 reference rows and 167,034,936 authenticated bytes including outputs. Peak aggregate RSS was 656,740,352 bytes and peak additional disk was 752,453,399 bytes.

Pilot evidence is in `data/v2/stage7/history_pilot_202511_v1`. Reuse its manifest-bound counts and masks. Preserve its original authorization, receipts and counters. A single source-month pilot cannot establish final all-source zeros or full-run capacity.

| Pilot phase | Seconds |
| --- | ---: |
| Input authentication | 2.50 |
| Projected reads | 2.12 |
| Aggregation | 9.72 |
| Exact parity | 0.34 |
| Output write and authentication | 0.44 |

## Proposed full-run grant

| Counter | Nominal new work | Proposed ceiling |
| --- | ---: | ---: |
| Historical ledger rows | 177,337,884 across 23 remaining ledgers | 188,106,820 |
| Stage 2 reference rows | 20,487,546 | 22,186,600 |
| Accepted Stage 4 forecast rows | 10,598,400 across 92 partitions | 10,713,600 |
| Authentication, including retained pilot, outputs and recovery | Measure | 8 GiB |
| Wall time including authentication, processing, reconciliation, publication and recovery | 15–45 minutes, provisional | 5,400 seconds |

One worker. Aggregate RSS ceiling 2 GiB. New disk ceiling 8 GiB including scratch, failed and retained full-run outputs. Maintain 10 GiB free disk and system RAM reserves of 1 GiB at launch and 512 MiB during execution. DuckDB uses one thread, 512 MiB memory and 1 GiB spill. Charge every retry. Recovery allowance covers at most one scoped replacement unit per applicable read category, without repeating accepted November processing. Authenticate all reused files within the new grant. No Stage 1 trip scans, ZIP or CSV processing, model fits, new downloads, or PostgreSQL writes.

Nominal ledger, reference and forecast Parquet payloads together are about 4.05 GiB before projection, excluding retained outputs. Peak disk and runtime for the pack merge were not measured in the pilot. Validate worst-case phase coexistence and measured progress before launching each phase. Refuse an out-of-budget phase before it starts.

## Execution and acceptance

1. Implement and test bounded, immutable checkpoints and the date/bucket exporter with synthetic fixtures. Carry forward the same endpoint outcome and mask logic. Reuse the November proof and process each remaining ledger once where possible. Verify exact cohort count and mask parity in every source partition, directional totals and unknown dispositions.
2. Merge sparse UTC event-hour counts across all source partitions. Verify cross-month attribution and global coverage before deriving scoped zeros. Preserve candidate-hour and unbounded masks. Keep unsupported hours unavailable. Publish small versioned history and forecast packs by UTC date and eight stable station buckets. Preserve accepted Stage 4 points, intervals and held-out exclusions. Record both source and output pins.
3. After data verification, update only the local Explore candidate. Keep the working previews intact. Wire both modes and the two-station comparison, shared hour marker and axes, net flow, map/list fallback, and matched Scenarios handoff as agreed. Serve versioned packs only through a local review surface. Keep recorded IDs searchable, and limit pins to permitted geometry.
4. Report exact coverage and exclusions, reconciliation, times and peak resources. Verify keyboard, mobile, date/forecast changes, same-start and unavailable comparisons, map fallback, and unchanged working previews. Stop at design review. No Git mutations or deployment.
