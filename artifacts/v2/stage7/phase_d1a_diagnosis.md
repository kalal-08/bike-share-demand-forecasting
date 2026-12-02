# Phase D.1a — compact diagnosis and next evidence decision

Current continuation: the owner subsequently approved the exact D.1b grant below and it completed without new solves/admission/replay. Read `phase_d1b_temporal_diagnosis.md` for verified event mechanisms, final accounting and the separately proposed D.2 formulation/grant. This D.1a evidence/read request is historical and cannot be reactivated automatically.

## Completed scope

**D.1a completed; temporal attribution and policy refinement remain pending.** The approved changes are consolidated in `phase_d_kickoff.md`. This pass used only compact accepted summaries, the 315-row CSV, source code/contracts and proof/descriptor metadata. It did not decode any event-ledger body, forecast projection, original trip object or identity database; it invoked no admission, solver or replay and changed no production code.

Frozen diagnostic code and output are in `data/v2/stage7/lower_manhattan_phase_d1a_20261127_v1/`. The bounded compact reader authenticated the accepted Phase C manifest and its summary/verification pins and recorded 409,183 bytes of reads in0.0411 seconds. A separate explicit baseline-alignment cross-check read71,407 bytes. Total recorded diagnostic-script reads: **480,590 bytes**; this excludes ordinary instruction/code inspection and file `stat` operations. The reader's self-imposed safety bounds were8 MiB total/2 MiB per compact file/120 seconds; these are operational bounds on the owner's compact-review permission, not a reopened processing grant. All earlier counters/grants remain untouched.

## Verified reconciliation

All315 unique `(case, policy, station)` rows matched the accepted summaries: three cases, three policies,35 nodes each. Verified transfer vectors and integer distance cost, ten-bike budget, initial/post-transfer bikes/docks, station/fleet conservation, offered/attempted/success/failure/suppression arithmetic, failure deltas and retrospective classifications. Per-node baseline surrogate columns also match their NO_MOVE rows. Summed shortage/overflow and weighted objectives match each policy summary. Every optimized station/case satisfies both forecast-surrogate totals; all six tested transfer policies still fail realized no-worsening.

These checks reuse Phase C's independent hourly/event verification; they do not repeat it or independently reconstruct event trajectories in D.1a.

## Direct donor/receiver findings

| Stock | Donor5763.03 sends | Donor bikes after | Donor failed-pickup change | Receiver5805.07 receives | Receiver bikes after | Receiver pickup/full-return changes |
|---:|---:|---:|---:|---:|---:|---|
| 6 | 6 | 0 | +6 | 6 | 12 | −6 / 0 |
| 10 | 10 | 0 | +10 | 10 | 20 | −9 / +1 |
| 14 | 5 | 9 | +5 | 6 | 20 | −5 / +1 |

The donor's surrogate shortage remains11 in every matching baseline/optimized comparison. Its surrogate overflow falls7→1,11→1 and15→10 respectively. Thus the current reference totals explicitly permit these depletions; they did not violate the implemented protection equations. At stock10, the **entire transfer budget is concentrated in one move from5763.03 to5805.07**. It empties the donor and fills the receiver. Largest-donor shares of the optimized movement are60%,100%,50% at stocks6/10/14.

The largest optimized adverse effects are donor5763.03 (+10/+6/+5 pickup failures), followed by5374.01 (+4 pickups at stocks6 and14). Stock10 legacy HEURISTIC also adds five full returns at5905.12 and four at5679.08. The diagnostic ranking sums only positive additional failure counts; it is not a new optimization objective or a claim that pickup/return harms have equal business value.

**Important control:**5805.07 at stock6 improves pickups without increasing full returns. Do not classify every receipt of bikes as harmful, or assume a fixed maximum-fill rule from its stock10/14 failures. The temporal conditions are not yet established.

## Verified indirect-effect candidates

Four optimized station/case rows worsen despite no direct transfer:

| Stock | Station | Additional failed pickups | Additional full returns |
|---:|---|---:|---:|
| 6 | 5712.03 | 0 | 1 |
| 10 | 6072.06 | 0 | 1 |
| 14 | 5343.11 | 1 | 0 |
| 14 | 6072.06 | 0 | 1 |

Their initial/post-transfer inventory is unchanged. Under the simulator's deterministic fixed-population rules, changed linked arrivals/suppression are a credible explanation; aggregate rows do not identify the exact contributing ride or first divergence. Treat specific chains as **unresolved**, not proved. Reconcile using retained paired event facts before claiming causation.

## Verified model properties versus unresolved causes

The current implementation matches canonical C7: `S[h] = S[h−1] − d[h] + a[h] + uD[h] − uA[h]`, with bounded stock/slacks and an objective minimizing summed failure proxies plus moves. It neither orders individual pickup/return events inside an hour nor imposes a mandatory service transition that serves every available pickup. The independent transfer validator verifies C7 arithmetic/bounds/objective; the separate event validator reconstructs the actual linked replay.

**Algebraic witness, not a new solve or simulation:** with capacity1, initial stock1, departures `(1,1)` and zero arrivals, both schedules satisfy C7 and have total shortage1:

| Schedule | Hour1 end stock/shortage | Hour2 end stock/shortage |
|---|---|---|
| A | 0 / 0 | 0 / 1 |
| B | 1 / 1 | 0 / 0 |

The aggregate model can place the same optimal shortage in different hours, including a schedule that preserves a bike while assigning a shortage. Similarly, an hour with initial stock0 and one pickup/one return permits zero net shortage/overflow without identifying which event occurred first. These are **verified structural limitations of the documented surrogate**, not proof that either mechanism caused5763.03's specific failures or that the code violated its contract.

| Candidate mechanism | Evidence status | Cheapest discriminating evidence |
|---|---|---|
| Initial donor depletion and receiver saturation | Verified inventory arithmetic and observed outcome association | First differing paired events and stocks |
| Whole-window protection overlooks early pressure | Structural limitation verified; actual contribution unresolved | First critical prefix and surrogate slack schedule |
| Within-hour arrival/pickup order differs from aggregate expectation | Plausible; not yet observed | Retained timestamps/order and early forecast cells |
| Flexible/nonunique slack placement protects an optimistic reference | Feasibility/nonuniqueness verified algebraically; actual role unresolved | Saved NO_MOVE/OPTIMIZED hourly states/slacks |
| Linked departures alter arrivals at unmoved nodes | Supported network hypothesis | Occurrence-ID-linked paired event chain |
| Forecast target/scope mismatch or prediction error | Target distinction verified; error magnitude unresolved | Matching target/population alignment before error metrics |

## Forecast suitability: necessary population alignment

ADR-0011 targets snapshot-recorded independently qualifying endpoints. Phase C instead admits linked trips from a July-source subset, excluding23 underway rides and21 unresolved-endpoint rides. Some independently valid endpoints may therefore remain in the forecast target but be excluded from linked replay; exact target differences are **NOT_VERIFIED**. Do not assume the count difference equals44 forecasted endpoints, or calculate forecast MAE against replay failure counts.

The retained planning projection has point/interval forecasts, not matching held-out labels. Comparing it with replay-offered events can identify decision-scope timing differences, but cannot by itself measure model error against the original target. Proper target-aligned bias, residual correlation and empirical uncertainty diagnostics remain unresolved. Existing per-hour80% intervals do not supply a jointly calibrated24-hour/network uncertainty envelope.

The next targeted grant therefore does **not** claim to finish the full forecast-accuracy audit. It is the smallest read that can discriminate the direct/indirect temporal mechanisms. Request another narrowly justified source only if that result leaves a consequential decision unresolved; no broad research or residual scan is proposed.

## Refinement alternatives — conditional, not selected

1. **First decision:** determine whether a policy change is justified, or retaining the current method with explicit limitations is the appropriate result. Do not guarantee that any nonzero transfer can protect every station under unrestricted forecast error.
2. **Reserve-only or minimal time-aware refinement:** plausible candidates because direct depletion is concentrated, but reserve magnitudes/prefixes must come from declared decision-time evidence. Neither is approved or proved effective. Combining both is not the default.
3. **Concentration treatment:** demand-based constraints may complement a justified reserve; a universal percentage cap chosen to prevent this known example is not defensible evidence.
4. **Robust joint trajectories:** defer until earlier development/calibration evidence or explicit sensitivity assumptions support them. Independent interval extremes are not a joint calibrated scenario.
5. **Rolling/shorter windows:** defer; new origins, state and in-transit assumptions would materially expand the contract.

A possible NO_MOVE-feasible reserve constraint, **conditional on a justified reserve definition**, is:

`I'[i] ≥ min(I[i], R_bike[i])`

`K[i] − I'[i] ≥ min(K[i] − I[i], R_dock[i])`.

Both bounds contain the original inventory, even if the desired reserve is initially infeasible. Existing source-stock outflow and simultaneous-transfer constraints would still apply. This only specifies how to preserve NO_MOVE feasibility; it does **not** define/approve the reserve functions or guarantee service. Prefix constraints likewise need an explicitly justified temporal reference; blindly protecting an arbitrary nonunique CP-SAT schedule may add conservatism without addressing the cause. A new physical recurrence or within-hour ordering would require an explicit new policy version/contract decision, not a silent fix.

Potential affected paths after approval are `zone_policy.py`, the optional versioned optimizer branch, independent validation, focused tests, metering/controller binding and result-schema versioning. Forecast training, extraction, simulator and frontend remain unchanged unless evidence demonstrates a separately approved need.

## One ready next decision — bounded D.1b evidence grant

Approve **only stock10's already completed comparison**, chosen for development diagnosis: donor5763.03, receiver5805.07 and unmoved6072.06. Read the following five pinned payloads once each; exact descriptors are saved in `compact_findings.json`:

| Retained input | Exact bytes |
|---|---:|
| Phase C `evaluation_1/NO_MOVE.json` | 16,652,862 |
| Phase C `evaluation_1/OPTIMIZED.json` | 16,654,707 |
| Phase C `plans/case_1/NO_MOVE.json` | 98,325 |
| Phase C `plans/case_1/OPTIMIZED.json` | 98,556 |
| Phase A `planning_projection.json` | 1,767,282 |
| **Total** | **35,271,732** |

Authenticate through accepted references/completion pins before parsing. Keep output projections compact and read each payload once, using its bytes for hashing before interpretation. Do not copy full ledgers. Trace the first differing event at the three selected stations and up to512 distinct supporting occurrence/ride keys through recorded linked events. If that bound is insufficient, record the gap rather than silently continuing or claiming a complete causal explanation. Read the whole authorized pair for matched-population accounting; selecting bounded diagnostic traces is not truncating the admitted population.

| Proposed D.1b limit | Ceiling |
|---|---:|
| Continuous runtime including diagnostic binding/checks, reads, analysis and report | 900 seconds |
| Processing workers | 1 |
| Input payload bytes, exactly five files, one pass each | 48 MiB |
| Hash authentication/proof bytes, including outputs | 128 MiB |
| Compact metadata reads | 8 MiB |
| Retained replay-ledger records read | 43,320 |
| Retained surrogate node-hour records | 1,680 |
| Planning forecast cells | 1,680 |
| Auxiliary recorded timeline rows | 1,750 |
| Derived-work reservations | 2,000,000 |
| Supporting distinct ride/occurrence keys traced | 512 |
| Aggregate RSS | 2 GiB |
| New diagnostic disk, failures/proofs included | 64 MiB |
| Free disk / launch RAM / running RAM reserves | 10 GiB / 1 GiB / 512 MiB |
| Native solves, admission, new replay, identity queries, original source scans, fits | 0 |
| Automatic retries / scope expansion | 0 |

These are new proposed ceilings, not active authority or measured sufficiency. Input sizes leave room for hashes and compact output under the proposed128-MiB proof envelope; one-at-a-time JSON parsing/projection must fit aggregate RAM and disk safeguards. Use a fresh linked namespace and durable non-refundable counters. No dependency change, existing-database write, cleanup, Git or frontend change is included.

Deliver one temporal-mechanism report with exact event IDs, timestamps, ordering, before/after inventory, linked-return/suppression evidence and remaining uncertainty. Do not issue revised plans, re-execute transition rules or calculate target-misaligned forecast-error metrics. Stop for the next owner decision.

## D.2/D.3 validation and expansion planning

D.2's exact formulation and numeric implementation grant are **not ready for approval** before the discriminating evidence. As a planning reference, prior synthetic implementation used18m50s and98 native calls; do not infer that the same grant suffices for a new formulation or rerun its full tests by default. Request only focused new fixtures and relevant regressions after the change is specified. No testing starts now.

July can support an explicitly development-labelled comparison if separately authorized. Reuse compatible existing physical NO_MOVE/HEURISTIC/V1 outcomes, proving source/population/stock and version/hash compatibility. A new planning recurrence may require a new surrogate reference even when the physical NO_MOVE replay remains reusable. Do not assume four policies require four fresh reruns on an already evaluated window.

For distinct subsequent windows, first make a bounded exposure/availability inventory from existing metadata. Separate forecast training/calibration, earlier metric inspection, prior replay and policy-development exposure. Predeclare origin/population/geometry/inventory/budget, versions, uncertainty sources, parameter selection and qualification/expansion criteria before future outcomes. “Not used for rebalancing development” is not the same as unobserved data. Retain the strict all-node two-outcome criterion, record N/A correctly, and do not pool stock sensitivities as independent dates or hide harmed nodes in an average. A zero-transfer tie is not demonstrated service improvement.

An exact D.3 grant needs a chosen policy and finite window schedule, source/projection availability and solve/cache multiplicities. It would be invented precision to request one now. The proposed next action is solely the small D.1b read above; D.2/D.3 and geographic expansion remain gated. Page 3 can separately present the already supported negative results and limitations without waiting for broader coverage.
