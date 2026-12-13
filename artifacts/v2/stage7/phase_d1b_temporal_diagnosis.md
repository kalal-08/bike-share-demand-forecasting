# Phase D.1b — retained-event diagnosis and proposed methodological decision

## Verdict and scope

**D.1b completed. The stock-10 comparison has verified direct depletion, receiver saturation and linked-return spillover mechanisms.** It also contains an actual nonunique surrogate trajectory at an unmoved node. These findings justify testing a new, deterministic order-aware forecast scoring variant on synthetic fixtures. They do not demonstrate that the proposed variant improves real service or satisfies retrospective no-worsening.

Exactly five approved files were read once each, totaling **35,271,732 bytes**. Every SHA-256 matched before any JSON payload interpretation. The two ledgers matched **21,660 event identities and their exact order**; all43,320 saved ledger rows,1,680 saved surrogate rows,1,680 forecast cells and1,750 auxiliary timeline rows stayed inside the approved populations. The diagnostic selected24 outcome-changing events across22 supporting occurrence keys, below the512-key bound. No original source scan, identity query, admission, solver or new simulation occurred. Accepted/rejected results and closed grants remain unchanged.

Evidence and accounting: `data/v2/stage7/lower_manhattan_phase_d1b_20261127_v1/`, including `authentication_receipt.json`, `temporal_findings.json`, `supporting_event_traces.json`, `quantified_contributions.json` and final closure. The retained facts were compared, not re-executed through a simulator. Times below are **UTC**.

## 1. Donor5763.03 — verified direct depletion

The frozen transfer removes all10 bikes, changing initial stock10→0. The station's very first offered event is a pickup, before any return at that station:

| UTC time | Event | NO_MOVE | OPTIMIZED |
|---|---|---|---|
| 04:03:05.494 | `record:78210436:DEPARTURE` |10→9, accepted external pickup |0→0, rejected empty |
| 10:19:54.875 | `record:81168163:DEPARTURE` |1→0, accepted external pickup |0→0, rejected empty |

Between these events, ten pickups accepted by NO_MOVE are rejected under OPTIMIZED: **nine external departures and one internal departure**. There are no opposing pickup improvements at this donor. All ten additional failures occur before the two recorded stock paths first converge at10:19:54.875. The other eight exact IDs/timestamps are retained in the diagnostic output.

This establishes a direct inventory-depletion mechanism **within this matched replay**, rather than merely an aggregate association. It does not estimate real-world unmet demand or the effect under different inventories/arrival sequences.

### Why the saved surrogate did not protect those pickups

| Hour beginning | Rounded forecast pickups/returns | Replay-offered pickups/returns | NO_MOVE/OPTIMIZED surrogate end stock | Both surrogate shortages |
|---|---|---|---|---|
|04:00|3 /3|6 /4|10 /0|0 /0|
|05:00|2 /2|3 /2|10 /0|0 /0|
|06:00|1 /1|0 /0|10 /0|0 /0|
|07:00|1 /1|1 /0|10 /0|0 /0|
|08:00|1 /1|1 /0|10 /0|0 /0|

The first-hour raw points are2.7368002051 pickups and2.5231814731 returns, both rounded to3. C7 cancels those counts at an hourly level, permitting end stock0 and zero shortage even from an empty station. The first recorded action, however, is the04:03 pickup. This verifies the ordering/cancellation mismatch at the first failure. There are also count/timing differences between the point trajectory and this replay population, but those are **not target-aligned forecast-error estimates**.

The full-window surrogate shortage stayed11 after removal and overflow fell11→1. Thus the existing protection constraint was satisfied; it did not enforce pickup availability before same-hour returns or causal service transitions.

## 2. Receiver5805.07 — verified immediate saturation, later pickup gains

The receiver gets10 bikes and begins full:10→20 at capacity20. Its first offered event is a return:

| UTC time | Event | NO_MOVE | OPTIMIZED |
|---|---|---|---|
|04:12:40.030|`record:78041956:RETURN`|10→11, external return docks|20→20, external return rejected full|

That event accounts for the receiver's **one additional full-dock return**. Later, from10:52:33.185 through12:27:15.535, OPTIMIZED accepts nine pickups that NO_MOVE rejects: eight external and one internal. The paths first converge to empty at12:27:15.535, `record:81309141:DEPARTURE`.

The saved first-hour forecast rounds to3 pickups and2 returns. C7 predicts end stock20−3+2=19 with zero overflow. The actual first event is a return before any pickup creates space. This is a second, opposite-direction witness of within-hour cancellation concealing immediate service pressure. The later nine pickup gains do not erase the extra full return under the unchanged two-outcome criterion.

## 3. Unmoved6072.06 — verified linked-trip spillover

This station starts with10 bikes under both policies and receives/sends no transfer. The records identify its first stock divergence and the linked upstream event:

1. **11:49:55.682**, `record:80377758:DEPARTURE`, at5805.07: NO_MOVE rejects the pickup with stock0; OPTIMIZED accepts it from stock5→4.
2. **11:55:33.969**, `record:80377758:RETURN`, at6072.06: the corresponding NO_MOVE return is suppressed, leaving9 bikes; OPTIMIZED docks it, changing9→10. This is6072.06's first local difference.
3. **20:56:57.049**, `record:80374837:RETURN`, at6072.06: NO_MOVE docks at19→20; OPTIMIZED is already full at20 and diverts the return. Both stocks then converge at20.

The last ride's departure was accepted identically at6039.06 at20:53:52.037. The two changed outcomes at6072.06 are the extra docked linked return and the later additional full return; there is no direct transfer or pickup-failure change there. The matched records support the one-unit linked-arrival mechanism for its **+1 full return**. This is causal attribution inside the fixed deterministic paired replay, not a claim about real-world station operations.

## 4. A second linked consequence and the complete network delta

The donor's one changed internal pickup is:

- **09:49:10.047**, `record:81199664:DEPARTURE`,5763.03: accepted at4→3 in NO_MOVE, rejected at0 in OPTIMIZED.
- **09:52:57.334**, its return at5989.02: docked13→14 in NO_MOVE, suppressed at13 in OPTIMIZED.
- **15:45:10.037**, `record:81192121:RETURN`,5989.02: NO_MOVE rejects an external return at20; OPTIMIZED docks it from19→20.

Thus one fewer full return elsewhere is connected to a failed upstream pickup and suppressed arrival. It is not an unqualified independent service benefit.

The complete24 outcome changes reconcile exactly:

| Contribution | Pickup-failure delta | Full-return delta |
|---|---:|---:|
|Donor5763.03|+10|0|
|Receiver5805.07|−9|+1|
|Unmoved6072.06|0|+1|
|Linked5989.02 consequence|0|−1|
|**Network total**|**+1**|**+1**|

The ten lost pickups and nine gained pickups explain the net pickup change; all three changed full-return events explain the net full-return change. These are event-count contributions in this comparison, not a percentage decomposition of forecast-error causes. No alternative policy was generated or evaluated.

## 5. Actual discretionary slack allocation — verified, not just hypothetical

At unmoved6072.06, initial stock and both forecast trajectories are identical. Yet the accepted surrogate paths differ:

| Lead/hour beginning | Rounded d/a | NO_MOVE end stock, shortage, overflow | OPTIMIZED end stock, shortage, overflow |
|---|---|---|---|
|5 /08:00|1 /1|10,0,0|10,0,0|
|6 /09:00|2 /2|10,0,0|9,0,1|
|7 /10:00|7 /8|11,0,0|6,0,4|

At lead6 the optimized surrogate assigns one overflow despite starting that hour at10 with capacity20 and only two forecast returns. Its equation is feasible because slack can reduce state; it does not require overflow to occur only when the station is physically full. Later redistribution leaves the protected whole-window totals unchanged (shortage2, overflow9).

This is direct evidence that the model uses nonunique/discretionary slack schedules even where no initial inventory changes. C7's documented equations and arithmetic validator permit this; it is not evidence of an implementation-contract violation. It is, however, a concrete reason **not** to treat those states as physical inventory forecasts or build prefix safeguards around an arbitrary CP-SAT reference path. Pure prefix limits also leave the witnessed first-hour3/3 empty-donor cancellation and3/2 full-receiver cancellation unresolved.

## 6. Attribution limits and forecast gaps

Verified mechanisms are direct starting-inventory depletion/saturation, the first-event ordering mismatch, actual slack nonuniqueness and two explicit linked-return chains. The count contributions above account for the observed net service differences. It is not possible to partition these into independent percentages attributable to rounding, forecast error, ordering and boundary choices from this development comparison; those factors interact.

The forecast target is recorded qualifying endpoints, while replay uses an admitted linked July-source population. This diagnosis did not acquire matching held-out target labels or residuals and does not calculate MAE, bias, calibration or joint error correlation. The rounded-point versus replay-offered count table is a decision-scope timing diagnostic only. Individual nominal80% intervals remain insufficient to define a calibrated network/24-hour scenario envelope.

The two proposed extreme within-hour orders below are explicit deterministic sensitivities, not statistically calibrated uncertainty, guarantees for arbitrary mixed/interleaved orders, or fixes for forecast-count error and linked network coupling. Physical historical identity, true attempted demand, source/calendar completeness and real stock/capacity remain unsupported.

## 7. Methodological recommendation

Retain all V1 results as the accepted control and stop using a successful surrogate objective as evidence of realized protection. **Approve a synthetic-only D.2 study of uniquely determined, order-aware hourly scoring before adding reserves, prefix rules or stochastic scenarios.** This addresses both concrete structural weaknesses without choosing a reserve that merely prevents this known ten-bike move.

Comparison of alternatives:

- Retain V1 with limitations: valid research baseline, not demonstrated service protection.
- Reserve-only: might block empty/full starting states, but leaves arbitrary slack trajectories and requires an evidence-based reserve definition. Do not choose a universal percentage or fit a threshold to this donor.
- Prefix constraints on V1: do not remove first-hour net cancellation and may protect an arbitrary reference schedule. Not the first recommended correction.
- **Deterministic two-order scoring:** removes discretionary service/slack placement and explicitly exposes pickup-first and return-first risk using existing point forecasts. Chosen for synthetic testing, not accepted as effective yet.
- Robust residual trajectories or rolling dispatch: require additional evidence/contracts and are deferred.

No claim is made that a nonzero transfer can meet the strict realized criterion. If the new formulation supports only zero moves, retain that result without calling it service improvement.

## 8. Precise proposed D.2 formulation — not implemented or approved

Proposed identity: **`ZONE_ORDERED_HOURLY_V2`**. Keep exact recorded IDs, forecast/correction provenance,24-hour horizon, decimal half-up counts, one-shot integer moves, capacity/initial stock,408-arc graph and shared ten-bike budget. Preserve V1/default behavior.

For node i with capacity K, rounded counts d[h],a[h], define two **fixed sensitivity orders** q: departures-first (DF) and arrivals-first (AF). Initial planning state for either is z, the proposed post-transfer stock. Service and end stock are **deterministic**:

DF at each hour:

```text
servedD = min(S, d); shortage = d - servedD
U = S - servedD
servedA = min(a, K - U); overflow = a - servedA
S_next = U + servedA
```

AF at each hour:

```text
servedA = min(a, K - S); overflow = a - servedA
U = S + servedA
servedD = min(d, U); shortage = d - servedD
S_next = U - servedD
```

No discretionary rejection/overflow variable can alter the path for a fixed z/count sequence. NO_MOVE references are exact evaluations at the original I for each order, with explicit `EXACT_ANALYTIC_REFERENCE_V2` provenance—not fabricated native OPTIMAL statuses. This is a **new scientific policy/reference contract requiring approval**; it does not change V1's OPTIMAL-reference requirement.

For the bounded proposed domain `0 ≤ K ≤20`, precompute the four full-window integer totals `(D_DF(z), A_DF(z), D_AF(z), A_AF(z))` for every integer `z∈[0,K]`. Use the same OR-Tools solver and simultaneous transfer constraints, linking z and these totals through a finite allowed-assignment table. Retain only z values satisfying, for each node and each order:

`D_q(z) ≤ D_q(I)` and `A_q(z) ≤ A_q(I)`.

Every I is allowed, so zero transfers remains feasible even with severe demand/initial imbalance. This produces demand-dependent allowable stocks without an arbitrary reserve percentage. Continue outgoing≤initial stock, post-stock bounds, allowed arcs, budget and network conservation; incoming bikes never finance extra outgoing moves.

Use one objective:

`10,001 × Σ_i Σ_q (D_i,q(z_i) + A_i,q(z_i)) + Σ_arcs integer_meter_cost × moved_bikes`.

Scenario weights are exactly1 and movement is counted once. The primary sum remains an integer, and movement is bounded by10×1,000=10,000, so10,001 still proves strict primary dominance. Check safe native integer domains for both scenario totals before building the table; do not rely solely on V1's one-scenario bound. Positive move costs select zero moves on an equal primary score. No extra tie-breaking solve or claim of a unique mathematical transfer vector.

References/table evaluations are exact forecast-score arithmetic, not authentic event replay. Nevertheless **none was computed on authentic inputs in D.1b**. D.2 may exercise only generated fixtures. New FEASIBLE incumbents need independent table/reference/physical checks and disclosed gaps; UNKNOWN/no incumbent is unresolved, not a fabricated plan; no automatic retry.

This proposal does not establish worst-case protection for every possible within-hour interleaving or correlated network trajectory. Acceptance in later D.3 remains the unchanged complete-station replay criterion.

## 9. D.2 affected paths and focused tests

Proposed narrow additions/changes: version-dispatched scoring in `zone_policy.py` or one small companion module; a V2 allowed-table branch in `optimizer.py`; independent V2 reference/solution validation; focused tests; meter categories for table substeps and callbacks; and future controller/reader schema version binding. Preserve previous solver, heuristic, event simulator, source extraction, models and accepted outputs. No new framework or dependency is needed.

Independent tests must not call the production table builder as their expected-value oracle. Use explicit hand-counted paths and small enumerated fixture references. Cover:

1. Empty starting station with equal same-hour pickups/returns: DF shortage must not disappear through net cancellation.
2. Full station with net-negative same-hour flow: AF overflow must still be represented.
3. Same initial stock/counts give one state path per declared order; discretionary slack cannot move losses between hours.
4. Both orders, unequal early prefixes, differing station profiles and initially deficient conditions.
5. Complete NO_MOVE feasibility, integer-table integrity, missing input refusal and2-scenario objective dominance.
6. Shared donors, source-stock outflow, receiver capacity, allowed arcs, conservation and no reuse of incoming bikes.
7. Native statuses/bounds, no automatic replacement solve, immutable compatible checkpoint reuse and failure charges.
8. Paired linked-trip/ghost-return and unchanged retrospective qualifier, using synthetic fixtures only.
9. Legacy V1/heuristic compatibility at the actual affected boundary; reuse earlier valid evidence instead of rerunning broad suites.

Future controller loaders must reject authentic candidate/forecast paths during D.2, including the already inspected D.1b files. The purpose is correctness of the new scoring contract, not tuning or evaluating it on July.

## 10. Proposed D.2 numeric grant — one owner decision

Approve the **new V2 scoring/reference contract and this synthetic-only grant together**, or amend them. Both remain proposed.

| Resource | Proposed D.2 ceiling |
|---|---:|
| Continuous clock, including implementation, tests and handoff |1,800 seconds|
| Processing / solver workers |1 /1|
| Synthetic native solves / per-solve limit |60 /5 seconds|
| Reserved native milliseconds |300,000|
| Synthetic forecast-cell reservations |100,000|
| Synthetic ordered-substep/reference/table work |charged at≥2 derived units per ordered service substep|
| Total derived-work reservations |20,000,000|
| Synthetic admissions / replays |20 /20|
| Cumulative synthetic admission-input records |100,000; ≤20,000 per call|
| Cumulative synthetic replay-event outcomes |200,000|
| Nodes / capacity / horizon per fixture |≤100 /≤20 /24 hours|
| Metadata/proof reads |64 MiB|
| Aggregate RSS / additional disk including failures |2 GiB /128 MiB|
| Free disk / launch RAM / running RAM reserves |10 GiB /1 GiB /512 MiB|
| Authentic payload reads, identity work, source scans, fits |0|
| Automatic retries, scope expansion, frontend/dependencies/Git/cleanup |0|

These are ceilings, not demonstrated sufficiency. Compile/schema checks and focused tests must establish enforceable counting before native work, including indirect scoring helpers and failed calls. Generate exact small NO_MOVE references without native solves; any retained V1 fixture solves count within60. Reserve all table substeps and independent verification rather than hiding them as free preprocessing. Use a fresh versioned grant/namespace; do not borrow unused D.1b or Phase B/C authority.

D.2 stops at synthetic verification, a frozen implementation version and a separately sized D.3 proposal. A failed fixture, incompatible contract, exhausted limit or inability to produce a feasible zero-move reference is reported honestly.

## 11. D.3 remains gated

If D.2 passes, first propose one explicitly development-labelled July comparison, reusing existing NO_MOVE/HEURISTIC/V1 event results only with source/population/stock and hash-compatibility proof. Do not assume that an unpinned intermediate classification file is automatically an authenticated cache. Exact new reads, references, solves and replays must be sized after that compatibility preflight; do not rerun three old policies simply because V2 was added.

Subsequent effectiveness evaluation needs a finite, predeclared set of distinct windows and an exposure ledger separating forecast training/calibration, prior metrics, replay inspection and policy development. Freeze all plans before evaluation-only outcomes. No window, graph, stock or reserve parameter may be selected after seeing evaluation results and then advertised as independent validation. Zero moves/unchanged outcomes do not establish improvement; harmed nodes cannot be hidden by averaging. Forecast/mapping expansion and Page3 implementation remain separate decisions.

## 12. Resource consumption, failures and preservation

The five-file read/analysis worker took **0.5923 seconds** (guard runtime0.6051s) after binding; its original-clock elapsed time at that receipt was172.3769s. Peak worker RSS was147,910,656 bytes (141.06 MiB), sampled diagnostic disk29,666 bytes, minimum available RAM9,976,770,560 bytes and minimum free disk66,276,347,904 bytes. Final report/traces add only small bounded output work; `closure.json` records final time, counters and footprint under the same900-second clock.

Final verified closeout occurred at **635.5734 seconds (10 minutes36 seconds)**. Final reservations:35,271,732 input bytes;37,205,376 authentication/proof bytes;1,792,199 metadata bytes;1,540,000 derived units;43,320 ledger rows;1,680 surrogate rows;1,680 forecast cells;1,750 timeline rows;22 keys. Final sampled code/report-inclusive disk was569,477 bytes before the small closure receipt. All approved ceilings were respected. The grant is closed, no worker remains active and D.2/D.3 are not authorized.

Payload input charged35,271,732 bytes; ledger/surrogate/forecast/timeline reservations were43,320/1,680/1,680/1,750;22 keys were traced. A conservative1,500,000-derived-unit envelope was charged before the bounded analysis, followed by explicit reporting work, under2,000,000. Authentication includes all five hashes before parse plus metadata/output proofs. No payload was reread, no charge refunded and no clock reset.

The first launcher failed to import the repository package **before any payload read**. Its code and binding failure are retained; the import path was corrected before the sole evidence-read attempt. No authentic read/analysis retry occurred. Existing accepted/rejected files, their hashes, all prior accounting and production/frontend code remain unchanged. Stop after this report; D.2 implementation and D.3 evaluation require separate approval.
