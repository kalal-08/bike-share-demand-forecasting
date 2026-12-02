# V2 results: completed local research

This summary supports the project's V2 resume claims. It records completed processing and held-out forecasting evaluation; it does not imply a deployed service or successful operational rebalancing. The [current README](../../README.md) leads with V2; the [preserved V1 reference](../V1_REFERENCE.md) keeps the original PostgreSQL study separate.

## Data and scope

| Measure | Accepted result | Meaning |
|---|---:|---|
| Source months | 24 | October 2024 through September 2026 |
| Physical trip-record occurrences processed | 92,085,994 | Source occurrences, not a claim of this many independently eligible unique rides |
| Historical catalog | 2,674 recorded station IDs | Historical coverage; an ID does not establish physical-station continuity |
| Forecasting cohort | 100 IDs | Training-selected and frozen; not forecasts for every catalog ID |
| Forecast panel | 3,504,000 rows | Station-hour-direction rows, with pickups and returns counted separately |
| Forecast horizon | 24 hourly leads | Origin-safe predictors and chronological evaluation |
| Evaluable frozen-test predictions | 10,543,200 | 5,271,600 cells per direction; repeated leads/origins are not unique trip counts |

V2 canonical data are immutable local Parquet. SQL/native aggregation and Python produce derived panels and exports. PostgreSQL belongs to V1; V2 did not duplicate all canonical trips into it. Snapshot counts, unavailable values, DST ambiguity and observed zeros remain distinct. Station history and evaluated forecast coverage are different scopes.

## Held-out forecasting results

| Target | Model MAE | Matched weekly-baseline MAE | Relative MAE reduction | Empirical 80% interval coverage |
|---|---:|---:|---:|---:|
| Pickups / departures | 5.2027 | 5.7437 | 9.4% | 79.892% |
| Returns / arrivals | 5.2274 | 5.6198 | 7.0% | 79.807% |

Relative reduction is `100 * (baseline MAE - model MAE) / baseline MAE`, rounded to one decimal place. Comparisons use identical eligible cells across a 92-day frozen test period. Model selection used validation only; test results did not tune the predictor. These are MAE reductions, not the separate V1 validation-WAPE results. Interval coverage is empirical, not a guaranteed joint network confidence level.

## Rebalancing result

The July 35-ID ordered-policy development evaluation completed with three OPTIMAL solves and zero selected transfers. All three cases matched NO_MOVE outcomes; none demonstrated service improvement. Strict forecast protections fixed 34 stations to their original inventories, and conservation fixed the remaining station. Do not claim fewer failed pickups, fewer blocked returns, revenue improvement or an operational dispatch solution from this evaluation.

## Provenance

The companion [compact receipt](v2_results_receipt.json) records the exact counts, source-report hashes and accepted-manifest fingerprints used for this summary. Documentary reports, plans, failure history and compact evidence under `docs/` and `artifacts/v2/` remain eligible for publication. Full runtime datasets, private manifests and database/accounting originals under excluded storage remain local. A fingerprint identifies retained evidence; it does not make excluded data publicly reproducible or replace a new verification run.

Implementation is in `src/v2/`, with controllers in `scripts/` and synthetic fixtures in `tests/v2/`. Contracts and applicable ADRs are under `docs/`. Do not run historical grant-bound controllers as a fresh experiment without the required inputs and a new bounded authorization.

Public CI deliberately distinguishes legacy unit tests from V2 syntax checks. It does not currently claim to execute the full V2 scientific verification suite. Existing Windows V2 environment pins are retained as a historical lock, not presented as a validated Linux installation recipe.
