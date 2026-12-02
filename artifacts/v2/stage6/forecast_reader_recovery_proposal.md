> Historical proposal: approved/executed for the July pilot and now closed. See batch2_closure.json and next_batch3_proposal.md; this is not active execution authority.

# Stage6 July forecast-reader recovery

Status: ready for one owner row-limit amendment; no retry executed.

The accepted output uses `prediction_status`; the raw-model interface uses `status`. I missed this rename in the selected reader. PyArrow omitted the unknown requested column, then admission failed. The reader now maps the accepted status explicitly, rejects missing fields before row decoding, reserves the full object before reading and checkpoints selected rows before admission. Seven focused regressions passed in2.42seconds. Original executed code, failed receipt, authorization and counters remain preserved.

The failed pass reserved115,200 forecast rows. The original cap120,000 leaves4,800; the file has one115,200-row group. A new correct read needs115,200 rows. Smallest increase: **110,400 additional forecast rows, cumulative230,400**. A filtered-output count must not be substituted for decoded input rows. No valid selected-row checkpoint survived the first failure, so it cannot be reused.

Source extraction, identity queries, native solves and policy replays have not begun. All original source, RAM/disk, authentication, solver and replay limits remain sufficient as currently proposed. Approximately2725seconds remained on the original continuous clock when this proposal was recorded; the clock continues, no reset or extension requested. If it expires before recovery, renewed runtime would be a separate boundary.

Approve one linked increase of110,400 forecast rows to230,400 total for the corrected read of the SAME July forecast object. Preserve the115,200 failed reservations and all other charges; no refunds. Change no other limit. Then continue the already approved one-case July pilot within the original grant. No extra source attempt/month, expansion, cleanup, Git mutations or Stage7.
