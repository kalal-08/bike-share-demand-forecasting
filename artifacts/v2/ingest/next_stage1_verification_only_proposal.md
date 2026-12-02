# Next Stage 1 action — zero-CSV May completion, then conditional June

Status: PROPOSED ONLY. No additional processing is approved or executed here.

## Observed boundary

May's fresh source proof is complete and durable: 4,694,878 rows, all five member
EOF/CRC/SHA checks, correct inherited offsets and full canonical-field comparison.
Independent output comparison reached all 8,555,249 April–May occurrences. The
frozen verifier returned from typed manifest verification, then stopped at the
runtime ceiling during post-verification preserved-file hashing. No candidate or
accepted manifest was saved; no private cache check ran. The in-memory manifest
and logical digest are not durable evidence and must not be invented or guessed.

Original failed receipts, source proof, comparison failures and candidate Parquet
are retained. June is unstarted. No additional May CSV scan or source download is
necessary or proposed. The observation JSON is not a process-issued admission proof.

## Proposed bounded authority

Authorize one verification-only completion with **zero additional CSV rows**, no
downloads, no whole-output copies and **at most 1,800 new processing seconds**.
This is a proposed safety ceiling, not a verified minimum runtime or a PASS promise.
Carry forward the full measured May charge of 6,408.011147199897 seconds, including
conservative startup/termination accounting; do not cap or refund it to the old
nominal ceiling. Proposed May total: **8,208.011147199897 seconds**. Keep June's
**6,500,000 reservations / 3,600 seconds / 8 GiB** entirely unchanged and unused
until May passes. Proposed May–June time ceiling: **11,808.011147199897 seconds**;
including April's preserved 2,877.2418560999213 seconds: **14,685.2530032998183**.

Row ceilings do not change: May 9,398,000 (fully reserved), current cumulative
17,126,000, final May–June/April ceiling 23,626,000. Physical bounds do not change:
May 6 GiB, combined additional disk 14 GiB, total retained disk 18 GiB, aggregate
RSS 2 GiB, free disk 10 GiB, available RAM 1 GiB at launch and 512 MiB at runtime.
Current retained Stage 1 data is 7,308,034,844 bytes; May is 4,184,212,415 bytes.
All failed outputs and temporary-attempt artifacts remain included in these caps.

## Required preparation before another real-source verification

1. Measure the read-only hashing/resource-guard hot path with synthetic fixtures.
   The observed timeout occurred inside digest's guard callback. Repeated full
   filesystem/process sampling is a candidate overhead, not a measured exclusive
   cause. Preserve the watchdog cadence and all RSS/disk/free-space/time enforcement;
   do not remove authentication or weaken a scientific/quality gate to save time.
2. Add a durable, hash-bound verification-phase checkpoint before the expensive
   post-verification preserved-file scan. Keep the descriptor private and explicitly
   non-admitted until post-authentication, cache checking and atomic publication
   finish. Do not retroactively claim that this missing checkpoint existed.
3. Reuse the existing durable source proof and unchanged typed inputs. Reconstruct
   any missing verifier descriptor from those inputs; never decode May CSV again.
   Pin each completed verification phase so another late failure cannot require
   needless repeated full-field verification. Test interruption/clock/debt behavior
   synthetically before spending the new real-data clock.
4. Authenticate retained bytes and finish the private zero-source-reparse cache
   check. Publish acceptance only if every current gate passes within the grant.
   If no safe implementation fits these limits, stop with precise evidence.
5. After May acceptance, proceed automatically with June's first cached ingestion
   under its already approved limits and complete source/duplicate/endpoint/cache
   reconciliation. No extra confirmation between passing months is required.

No other month, raw-data acquisition, dependency change, training, PostgreSQL
write, Git mutation or Stage 2 is included. After May/June acceptance, prepare the
next source-month proposal using measured retained-snapshot costs and the existing
24-month inventory. March 2026 is a possible contiguous/DST candidate, not an
authorized download. Do not assume the current retained-disk budget supports the
entire 24-month history or count partial samples as complete archives.
