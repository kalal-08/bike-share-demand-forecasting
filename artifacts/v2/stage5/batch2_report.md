# Stage 5 Batch 2 completion

**BATCH2_PASS_RESEARCH_SCOPE. Stage 5 remains IN_PROGRESS.**

One accepted February source object was scanned exactly once. The origin was 2026-02-15T05:00Z for 24 hours; nodes were the first three ordered training-frozen recorded IDs (6140.05, 5788.13, 6233.04). Synthetic capacity20/stock10/seed42/RETURNS_FIRST was frozen before event access. No forecasts, new months or physical-station claims were introduced.

## Reconciliation and replay

1,219,444 source rows = 1,218,399 outside the selected source/node/time scope + 1,045 scoped occurrences. Of those scoped records: 509 eligible inflows, 522 outflows, 12 internal trips, one pre-origin ongoing exclusion and one unresolved linked endpoint. Thus 1,043 admitted trips produced 1,055 offered events. No scoped duplicate/conflict exclusions occurred; all 1,045 ride keys were resolved against the pinned final 24-generation identity chain with 5,225 probes and 15 SELECTs. The final identity decisions and occurrence provenance are retained privately.

Global source-quality flags remain separate overlapping diagnostics: start ID unassigned=1,119; end ID unassigned=8,058; start/end unresolved time=0/0. These are source-wide recorded-assignment flags, not all-cohort demand losses. Unknown endpoints never become external flows. The ongoing arrival exclusion is 1/522 = 0.1916% of otherwise eligible in-horizon arrivals.

Independent validation checked every one of the 1,055 events with zero conservation/capacity violations. No-move outcomes: 498 accepted departures, 36 synthetic empty-inventory rejections, 477 docked returns and 44 synthetic full-dock rejections. Final synthetic stock is 6140.05=9, 5788.13=0, 6233.04=0. These are counterfactual mechanics under invented initial inventory/capacity, not measured stockouts or operator performance.

Immutable event-cache publication, exact cache projection comparison and the normal accepted replay cache succeeded with zero source reparse. Row-level records remain local and ignored. Public closure includes aggregates and references only.

## Costs and recovery

Worker acceptance occurred at 339.600 seconds from original activation; the linked grant remains cumulative through handoff. One authentication-only stop preserved 25 completed proofs. The old guard generated 14,374,057 other I/O operations in approximately 222 seconds because it repeatedly censused prior fixtures at each hash chunk. A tested phase-scoped guard retained the background watchdog, deducted inherited bytes and throttled synchronous census calls to 0.5 seconds. Completed proofs were reused; the incomplete hash reservation and all elapsed time were retained. No source rows had been read at that stop. After the guard revision, remaining authentication took 43.708 seconds, extraction 4.062 seconds, identity classification 1.949 seconds and replay/independent validation 0.673 seconds. No grant was reset or expanded.

Reservations at closure: source rows=1,219,444; source file bytes=218,250,169; authentication=11,257,717,874; derived rows=3,664,632; identity keys=1,045; key-generation probes=5,225; SELECTs=15; event outcome rows=1,055; extraction attempts=1. Resumed-worker observed peak RSS=306,479,104 bytes; active workspace peak=8,634,947 bytes; original interrupted-phase peak telemetry was not durably retained. Sampling and logical source-byte charges do not establish exact device I/O or instantaneous maxima.

## Tests, scope and handoff

Reused 37 passing Batch 1 checks and recorded owner acceptance. New adapter/meter plus impacted publication checks: 13 passed in 2.03 seconds; guard revision: 8 passed in 1.23 seconds. Red attempts and development execution are separately retained. Fresh review findings were corrected with regression tests before authentic extraction. No broad suite rerun was needed.

The 24-month audit remains metadata-only; replayed source months contains only 2026-02. Physical historical identity and complete contributing-archive/calendar coverage remain NOT_VERIFIED. NY wall-time interpretation remains OWNER_APPROVED_PROVISIONAL. Source ID support is observational research eligibility, not historical physical validity.

See `next_batch3_proposal.md`: the 11 remaining cached cases appear to fit the existing proposed 900-second cached plus 900-second closeout slices. Batch 3 is not executed. No cleanup, downloads, dependency changes, PostgreSQL writes, Git mutations or Stage 6 occurred.
