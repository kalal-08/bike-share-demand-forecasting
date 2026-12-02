# Citi Bike Forecasting & Rebalancing

## Start here

Before repository work, verify `git status --short`, `git branch --show-current`
and `git rev-parse HEAD`. Preserve all existing modified and untracked files.
Read the latest owner request, [PROJECT_STATUS](docs/PROJECT_STATUS.md) and
[HANDOFF](docs/HANDOFF.md) for the active stage, authorization and next action.
Read-only requests authorize inspection, not fixes or source processing.

## Sources of truth

- For requirements and stage gates, use the canonical
  [master plan](docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md), especially the
  current stage and affected contracts, rather than importing another roadmap.
- For contract changes, read [Phase 2 amendments](docs/PHASE2_CONTRACT_AMENDMENTS.md)
  and applicable owner-approved [ADRs](docs/adr/). Their explicit supersession
  clauses override conflicting historical plan/PDF wording. Ask the owner about
  unresolved conflicts; a proposed ADR is not approval.
- For timestamp work, read [ADR-0006](docs/adr/0006-provisional-new-york-timestamps.md).
  For endpoint targets, identity, completeness or replay eligibility, read
  [ADR-0007](docs/adr/0007-known-id-recorded-endpoints.md) and master C2–C6.
  For snapshot admission, read [ADR-0008](docs/adr/0008-stage0-source-snapshot-admission.md).
- For validation claims, inspect the relevant artifacts under `artifacts/v2/`
  and [VERIFICATION_LOG](docs/VERIFICATION_LOG.md). Plans, fixtures and old test
  totals are not fresh execution evidence.

## Scope and preservation

Keep the approved Stages 0–8 structure. Preserve V1 history, `src/`, SQL,
original tests, requirements, CI, figures and reported metrics unless the owner
explicitly authorizes a scoped change. Reuse existing Stage 0 probes/tests;
create later-stage modules and workflows only when that stage is authorized.

For Stage 0 execution, read the current handoff and applicable execution ADR before
processing source. [ADR-0009](docs/adr/0009-stage0-final-verification-authorization.md)
records the latest bounded April authorization; it preserves prior failures and
cumulative debt. This file grants no extra download, experiment, training,
PostgreSQL write or dependency change. Remaining budget alone is not permission,
and a Stage 0 verdict never authorizes Stage 1 automatically.

## Scientific invariants

- For the active Stage 2 research branch, read
  [ADR-0011](docs/adr/0011-snapshot-scoped-recorded-id-research-target.md).
  `SOURCE_SNAPSHOT_RECORDED_IDS_V1` is snapshot-recorded ID activity, not proven
  physical identity or calendar totals. Provider evidence is not a prerequisite
  for that narrowed target; original known-ID counts stay NULL where unsupported.
  Label correction vintage and training-only cohort vintage are separate. Later
  activity/global conflict flags cannot select or refreeze the training cohort.
  Stage 2 V3 is PASS_RESEARCH_SCOPE. For accepted pins, cleanup status and closed
  grants, read PROJECT_STATUS/HANDOFF and artifacts/v2/stage2/stage2_v3_closure.json.
  Historical v1/v2 PASS claims remain withdrawn and their bulk is retired;
  compact evidence and all accounting remain. Use the accepted V3 normal reader.
  The imported legacy meter/benchmark helpers remain active dependencies.
  Stage 3 requires separate owner authorization.

- The original `KNOWN_ID_RECORDED_ENDPOINTS_V1` branch counts independently valid, time-appropriate
  station endpoints. Preserve unassigned endpoints in a provenance-linked
  directional ledger; distinguish them from valid out-of-cohort endpoints.
  Nonempty IDs, names, coordinates and current GBFS do not prove past validity.
- `NY_WALL_PROVISIONAL_V1` is `OWNER_APPROVED_PROVISIONAL`, not provider verified.
  Preserve raw timestamps/provenance, convert only unambiguous times, quarantine
  fall-back ambiguity and flag both candidate UTC hours. Respect 23/25-hour days.
- Incomplete source or unresolved production eligibility remains NULL/ineligible;
  allow zero only under the approved completeness contract. Snapshot completeness
  is not calendar-window completeness. `SOURCE_SNAPSHOT_ONLY` output cannot prove
  historical identity or replace production labels; ADR-0008 supports conditional
  admission only, not full PASS.
- Keep cohort selection training-only, features and baselines origin-safe, and
  labels mature for all 1–24-hour leads. Report eligibility/exclusion denominators.
- Keep linked-trip replay eligibility separate from endpoint forecasting.
  Unassigned endpoints never become synthetic external flows. Inventory is
  synthetic; instantaneous transfers are not truck routes, solver slacks are not
  observed failures, and simulated benefits are not measured operational impact.

## Validation and handoff

For Stage 0 probe changes, use the existing environments and synthetic tests:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short
.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short
git diff --check
```

For documentation-only changes, check referenced paths, contract consistency
and the diff; a source scan or test-suite rerun is not required. Record exact
commands/results for executed checks and mark unexamined claims NOT_VERIFIED.
Update status/handoff/evidence when the checkpoint changes, without duplicating
the plan. Stop at the authorized stage boundary and report remaining approvals.

Keep raw/private data and credentials out of public artifacts. Never print
secret values; report only presence, blank or missing. Code licensing does not
grant rights to third-party data. Public artifacts need individual rights review.

Stage, commit, push, pull, merge, switch/create branches, deploy or modify shared
systems only with explicit owner authorization for that action. Leave work
unstaged and uncommitted when requested.
