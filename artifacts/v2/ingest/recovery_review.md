# Verification-only recovery review and disposition

Independent static reviewer: /root/april_recovery_review. The review was read-only;
the reviewer inspected no private data, live accounting, runtime output or tests.
The main thread supplied execution and synthetic-test evidence separately.

## Findings

1. Important: the executed recovery wrote COMPLETE before its required cache
   check. A watchdog os._exit or external interruption could bypass Python cleanup
   and leave authenticated acceptance with incomplete checking/stale clock debt.
   Disposition: reproduced with a synthetic child-process os._exit(91), then fixed.
   The corrected protocol keeps a private candidate descriptor and PENDING_CACHE_CHECK
   receipt, verifies a fresh durable zero-reparse candidate read, then publishes.
   An interrupted run retains a conservative processing upper bound. The corrected
   code has synthetic proof only; it did not process the real candidate again.

2. Important: the accepted full Stage 0 report pins its folder and aggregate
   provenance, not the original bytes or complete logical fingerprint digest of
   ledger.sqlite. Hashing the ledger now cannot authenticate its acceptance-time
   identity. No corruption was alleged.
   Disposition: unresolved BLOCKER. Existing ledger hashes in snapshot_validation.json
   and final_verification_validation.json identify snapshot-20261020T144651 and
   snapshot_retry-20261020T154203, not snapshot_memory_recovery-20261020T203348.
   The current recovery implementation now requires a valid acceptance-time ledger
   pin; it never fills that pin with a newly observed hash. The grant/evidence from
   the stopped attempt remain unchanged. No new real-data attempt is authorized.

3. Minor: WHERE OR replay_eligible discarded NULL as UNKNOWN, so it did not enforce
   exact FALSE in the quality ledger.
   Disposition: a NULL-damage fixture reproduced this; the verifier now uses
   replay_eligible IS DISTINCT FROM FALSE. Focused regressions pass.

## Stop and validation

The controller stopped session 92349 fail-closed before publication after these
findings. Exit 1 and absence of its process establish terminal state; the orphaned
ACTIVE receipt is not treated as a live worker. Its original bytes remain preserved,
with a terminal/debt addendum in recovery_closure.json. No accepted manifest or
cache hit exists. No retry, rebuild, CSV decoding, new month or download followed.

All three new regressions were observed RED before the corrections. Final focused
suite: 63 passed in 34.54 seconds. Bare V2 full-suite collection failed for the
existing missing dotenv dependency. Before the source attempt, the prior environment
passed 113 tests and V2 passed 169 with the four V1-loader exclusions. No unified
full-suite or Linux/CI PASS is claimed. No second independent review was performed.

The reviewer declined actual data/resource/runtime claims, fresh test execution,
historical station validity and production eligibility. The main thread records
only the observed terminal checkpoints; those declined data-science gates remain
unverified. The final recovery verdict is BLOCKED, not READY/PASS.
