# Resource sampler follow-on — checkpoint only

Observed: the live May worker remains inside its sole initial identity build.
A separate single guard census on the retained worktree took approximately
2.95 seconds under concurrent load. Main-thread row/hash checks and watchdog
checks can both enter a census before either updates the sample timestamp.
This is a performance risk, not evidence of corrupt source data.

Prepare a focused regression for overlapping censuses without editing any
executing module. If confirmed, the smallest proposed fix is one nonblocking
per-guard sampling lock around the existing census, with the runtime ceiling
checked before attempting that lock. Do not remove RSS/free-space/owned-disk
checks or change any ceiling. Phase-space reservations remain exact.

Do not stop the current uncheckpointed identity to apply this fix. Wait for an
authenticated full identity descriptor, or the normal terminal outcome. Any
checkpoint continuation must retain old code fingerprints, lock-owner evidence,
all elapsed debt and the immutable source/identity pins. It must reuse the built
identity, not allocate another initial build. A changed resource adapter requires
new explicit execution-lineage evidence; old proofs must not be backdated.

This file is not permission to extend runtime, reparse CSV, clean scratch, change
scientific contracts or process another source month. The approved May/June
grant and current goal boundary remain binding.

The isolated regression was observed failing as expected: while the watchdog
census was deliberately held open, the row-level check entered another census
and returned True instead of deferring. No production module was changed.
See `sampler_checkpoint_red.json`. The pre-launch 167-test result remains
historical evidence; it is not a claim that this new pending regression passes.

## Isolated candidate proof

An isolated copy under
`data/v2/stage1/source_once_may_1/sampler_candidate/april_pilot.py` adds only a
nonblocking per-guard sampling lock. Runtime is checked before that lock; the
existing census and all physical checks are retained. Three focused tests passed
in 0.34 pytest seconds, covering overlapping censuses, deadline enforcement and
monthly disk isolation. The test controller also sampled its RSS together with
the live worker; observed peak was 312,233,984 bytes during the 0.6900842-second
candidate run. This is a bounded test observation, not historical worker peak
telemetry or a full pipeline throughput benchmark.

Candidate SHA-256:
`af052eff5e2b4f95f07d03c521305b7468a7650ee1a061fe64e5db9160b30232`.
Production guard remains unchanged at
`2c88a98e68df8705d83cda441d9d6d0d45a3ca772c687c6de44659abd8112133`.
The active process has not loaded the candidate. Actual checkpoint deployment,
execution-lineage rebinding and fresh production regressions remain pending.

## Prepared verification-only entry point

`scripts/stage1_source_once_recover.py` is prepared but not executed on real data.
Five synthetic checkpoint cases first failed before implementation, then passed
in 6.29 pytest seconds. The helper authenticates the complete identity descriptor,
library anchor, identity bytes, source proof and exact parent/month/population.
It rejects a missing or altered descriptor, altered identity or wrong parent;
checkpoint authentication alone never implies independent verification PASS.

After a safe, authenticated checkpoint and explicit code-lineage preservation,
the proposed invocation is:

```powershell
.venv-v2/Scripts/python.exe -B -m scripts.stage1_source_once_recover --execute-approved-may-checkpoint-recovery
```

The entry point refuses a live owner, exhausted/stopped grant, absent built
identity, untested resource adapter or retained spill requiring a new scratch
namespace. It does not allocate an initial identity or extend resources. It
reuses `integrate_month` and then the existing June continuation, with the same
separate grants. Actual deployment and end-to-end recovery are NOT_VERIFIED.
