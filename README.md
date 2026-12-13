# Bike Share Demand Forecasting

**24 months of Citi Bike activity, hourly forecasts and an evidence-led rebalancing study.**

V2 processed **92.1 million trip records** and evaluated **24-hour forecasts**. The work is local research; no deployed service or operational rebalancing benefit is claimed.

**Public demo.** Explore uses fictional sample data. Scenarios shows an aggregate summary of a verified historical replay. Reproducing the private research requires separately obtained trip and inventory data. Bulk private packs are excluded.

## Problem

On a busy morning, a rider picks up a bike near home and returns it near work. As similar journeys build up, some stations can run short of bikes while others fill up, leaving little room for the next return.

The operator needs to decide where and when to move bikes before the next rush. A move that creates empty docks at one station can also leave too few bikes for pickups. Both sides of the problem matter.

## Approach

We use 24 months of Citi Bike trip history to understand hourly pickups and returns, then forecast the next 24 hours for the evaluated station cohort. Those forecasts provide the activity estimates for testing bike moves.

Each simulated plan is compared with leaving bikes in place. We check pickup and return outcomes across every participating station, alongside capacity and conservation rules. The aim is to support better planning with measured evidence; an accurate forecast alone does not prove that a transfer helps.

**Read next:** [Results](#completed-v2-results) · [Architecture](#architecture) · [Rebalancing findings](#rebalancing-what-the-experiment-actually-found) · [Evidence and contracts](#evidence-and-project-history) · [V1 study](#v1-preserved-postgresql-study) · [Verification](#verification-and-local-use)

## Completed V2 results

| Measure | Result |
|---|---:|
| Source history | 24 months: October 2024–September 2026 |
| Physical source-record occurrences | 92,085,994 |
| Historical catalog | 2,674 recorded station IDs |
| Training-selected forecasting cohort | 100 IDs |
| Forecast panel | 3,504,000 station-hour-direction rows |
| Forecast horizon | 24 hourly leads |
| Evaluable held-out hourly predictions | 10,543,200 |

Historical coverage and forecast coverage are separate: the catalog covers 2,674 recorded IDs. The original model benchmark covers 100 IDs at supported origins. The separate retrospective forecast expansion covers 2,097 additional IDs. Physical source occurrences are not a claim of that many independently eligible unique rides. Pickup and return records count as separate directions in the panel.

### Separate forecast expansion

The two-week forecast covered **2,097 additional IDs**, with **97.7%** of 1,530,810 station-date selections complete. It reduced matched hourly error by **10.8% for pickups** and **10.1% for returns** versus the weekly baseline. [Evaluation scope and coverage](docs/results/V2_RESULTS.md#forecast-expansion)

### Original forecast accuracy on the frozen test period

| Target | Model MAE | Matched weekly-baseline MAE | Relative MAE reduction |
|---|---:|---:|---:|
| Pickups / departures | 5.2027 | 5.7437 | **9.4%** |
| Returns / arrivals | 5.2274 | 5.6198 | **7.0%** |

The comparison uses **5,271,600 matched cells per direction across 92 test dates**. Model selection used validation only. The frozen test was not used for retuning. All 24 leads are included; these are hourly prediction cells, not unique trip totals.

Nominal 80% forecast intervals achieved empirical coverage of **79.892% for pickups** and **79.807% for returns**. These are measured marginal results, not a guaranteed joint network coverage level.

The error reduction calculation is `100 × (baseline MAE − model MAE) / baseline MAE`, rounded to one decimal place. See the [detailed results](docs/results/V2_RESULTS.md) and [machine-readable receipt](docs/results/v2_results_receipt.json).

## Architecture

Five components connect the source records to the results visitors explore. Processing, storage and analysis run locally; presentation consumes versioned exports.

```mermaid
flowchart LR
    Source["Data source<br/>Monthly Citi Bike archives"]
    subgraph Backend["Local analytical backend"]
        Process["Data processing<br/>Python + DuckDB / SQL"]
        Store[("Data storage<br/>Immutable Parquet + identity metadata")]
        Analyze["Forecasting and simulation<br/>scikit-learn + constrained planning / replay"]
    end
    View["Presentation<br/>Versioned exports + local previews"]

    Source --> Process --> Store --> Analyze
    Store -->|Historical activity| View
    Analyze -->|Forecasts and evaluated scenarios| View
```

Processing validates records and builds hourly activity. Parquet holds the canonical and derived data; pinned SQLite generations support identity lookup. Analysis produces 24-hour forecasts and tests transfers using reusable event caches and synthetic inventories. History, forecasts and simulation results remain separate in the exports.

Past-only features, chronological evaluation, explicit unavailable values and independent checks protect correctness. Authenticated checkpoints reuse completed work. V1 retains PostgreSQL; V2's finite static exports do not require an always-running database. Public delivery remains gated.

The [master plan](docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md) and [architecture contracts](docs/PHASE2_CONTRACT_AMENDMENTS.md) contain the full design; detailed evidence and ADRs are linked below.

## Rebalancing: what the experiment actually found

The final July development evaluation used **35 recorded IDs, 408 directed arcs and three synthetic stock configurations**. All three ordered-policy solves were OPTIMAL and selected **zero transfers**. Corresponding accepted NO_MOVE replays were independently verified and reused; no duplicate primary replay was needed.

Under the four per-station forecast protections, 34 of 35 stations could retain only their original stock. Fleet conservation fixed the remaining station as well. Every station therefore matched NO_MOVE outcomes, and **0/3 cases demonstrated service improvement**.

This is a retained research finding: the tested conservative formulation prevented useful redistribution. It does not establish fewer unsuccessful pickups, fewer blocked returns, revenue gains or a live dispatch solution. July had already informed method development, so it is not independent effectiveness validation. Read the [complete development report](artifacts/v2/stage7/phase_d3_report.md), including its twelve-policy comparison and limitations.

## Evidence and project history

Documentation and compact factual history are retained alongside the implementation. Earlier failures and superseded decisions are historical evidence, not current acceptance or execution authority.

| Evidence | What it supports |
|---|---|
| [V2 results summary](docs/results/V2_RESULTS.md) and [aggregate receipt](docs/results/v2_results_receipt.json) | Resume metrics, scope and evidence fingerprints |
| [Stage 1 closure](artifacts/v2/ingest/stage1_closure_report.md) | Accepted monthly source collection and ingestion accounting |
| [Stage 2 accepted closure](artifacts/v2/stage2/stage2_v3_closure.json) | 24 months, source occurrences, frozen cohort and panel reconciliation |
| [Stage 3 report](artifacts/v2/stage3/full_stage_report.json) and [two-origin review](artifacts/v2/stage3/two_origin_review.md) | Feature/target alignment, chronological schedules and reviewed examples |
| [Stage 4 completion report](artifacts/v2/stage4/completion_report.md) | Held-out forecasts, matched baseline errors, interval coverage and acceptance |
| [Stage 5 completion](artifacts/v2/stage5/completion_report.md) | Event-cache reuse, inventory conservation and replay behavior |
| [Stage 6 closure](artifacts/v2/stage6/batch3_report.md) and [analytical contract](artifacts/v2/stage6/stage7_analytical_contract.md) | Accepted finite scenario catalog, original optimization/replay results and interface boundaries |
| [Historical export/local Explore closeout](artifacts/v2/stage7/explore_local_closeout.md) | All-ID history scope and local interface coverage |
| [Temporal diagnosis](artifacts/v2/stage7/phase_d1b_temporal_diagnosis.md), [ordered-policy formulation](artifacts/v2/stage7/phase_d2_report.md) and [authentic evaluation](artifacts/v2/stage7/phase_d3_report.md) | Why the method changed, what was verified and the actual unchanged development outcomes |
| [Master plan](docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md), [contract amendments](docs/PHASE2_CONTRACT_AMENDMENTS.md) and [research-target ADR](docs/adr/0011-snapshot-scoped-recorded-id-research-target.md) | Architecture, scientific contracts and approved target |
| [Timestamp ADR](docs/adr/0006-provisional-new-york-timestamps.md), [snapshot-admission ADR](docs/adr/0008-stage0-source-snapshot-admission.md) and [storage ADR](docs/adr/0010-source-once-logical-collections.md) | Provisional time semantics, source completeness and immutable storage ownership |
| [Project status](docs/PROJECT_STATUS.md), [handoff](docs/HANDOFF.md) and [verification history](docs/VERIFICATION_LOG.md) | Current checkpoint and preserved historical work |

Full data, runtime databases, private manifests and executed-copy backups remain local. A hash identifies retained evidence; a compact public receipt alone does not make the excluded data independently reproducible. Do not activate historical grant-bound controllers without their required inputs and fresh bounded authorization.

## V1: preserved PostgreSQL study

The original V1 analyzed April–June 2026 using PostgreSQL and a 20-station cohort:

- 13,939,717 input rows; 13,939,205 unique trips loaded after removing 512 duplicate IDs.
- 43,680 station-hour observations.
- Random Forest reduced **validation WAPE by 16.9% for departures and 17.9% for arrivals** versus Seasonal Naive.
- Separate final-test MAE: 5.552 departures and 5.246 arrivals per station-hour.

V1's validation WAPE and V2's held-out MAE belong to different experiments and populations. They are not directly comparable improvement claims. V1 code, SQL, figures and PostgreSQL functionality remain intact. The [complete original V1 write-up](docs/V1_REFERENCE.md) preserves its methods, charts, data definitions and setup instructions.

## Repository guide

| Path | Purpose |
|---|---|
| `src/`, `sql/` and legacy pipeline scripts | Original V1 implementation |
| `src/v2/` | Snapshot ingestion, station-hour data, forecasting, modeling and operations |
| `scripts/stage*.py` | Bounded execution, recovery and verification controllers |
| `tests/` and `tests/v2/` | Unit, reference, contract and synthetic regression checks |
| `docs/`, `docs/adr/` and historical plans | Architecture, scientific decisions and handoffs |
| `artifacts/v2/` | Compact reports, receipts and documentary evidence |
| `data/v2/` | Ignored local accepted datasets, caches, checkpoints and private execution records |

## Verification and local use

The public workflow separates **V1/admission unit tests** from **V2 syntax checks**. The selected legacy/admission command passed **24 tests** in the local publication review. V2 scientific acceptance is supported by the separate retained reports; the GitHub workflow does not currently claim to run the full V2 behavioral suite.

With the existing V1 dependencies installed, run the same bounded unit selection from the repository root:

```powershell
python -m pytest -q tests/test_evaluate.py tests/test_features.py tests/test_load_trips.py tests/test_models.py tests/test_rebalancing.py tests/test_stage0_audit.py
```

The [historical Windows V2 lock](artifacts/v2/stage0/requirements-v2-windows-py313.lock.txt) records an environment; it is not a validated Linux setup recipe. Authentic V2 processing additionally requires the pinned local inputs and explicit resource limits. No download, full-history processing or model fitting is part of the syntax-only CI job.

## Interpretation and data rights

- Targets are **snapshot-recorded completed-trip endpoints**, not observed attempted demand or verified historical physical-station identity.
- Unavailable hours are not silently filled with zero. Source scope, correction vintage and provisional New York timestamp semantics remain explicit.
- Rebalancing inventories and capacities are synthetic. Instantaneous transfers are not truck routes or measured operational effects.
- The local interface and research exports are not presented as a deployed booking service or live inventory feed.
- The MIT License applies to project-owned code. Source data and derived artifacts remain subject to the [Citi Bike Data Sharing Policy](https://citibikenyc.com/data-sharing-policy); code licensing does not relicense them. Raw source archives are not distributed, and artifact-specific public rights still require review.

Data source: [Citi Bike system data](https://citibikenyc.com/system-data). Project-owned code license: [MIT](LICENSE).
