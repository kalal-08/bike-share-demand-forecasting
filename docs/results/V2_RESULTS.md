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

## Forecast expansion

A separate retrospective study used the same accepted trip history to forecast **2,097 additional qualifying IDs**. At one 06:00 New York start per date over 730 dates, **1,496,108 of 1,530,810** station-date forecasts had all 24 hourly leads in both directions (**97.7%**). Another 7,441 were partial and 27,261 unavailable.

| Target | Weekly baseline MAE | Two-week forecast MAE | Relative MAE reduction |
|---|---:|---:|---:|
| Pickups | 1.280 | 1.142 | 10.8% |
| Returns | 1.284 | 1.155 | 10.1% |

The candidate averaged the same UTC hour 168 and 336 hours earlier. The matched evaluation covered February 1 through June 29, 2026, excluding the June 10–23 pilot dates. It scored 6,794,208 pickup and 6,794,214 return predictions. The corrected run took 68.9 seconds, with 0.7 seconds for independent readback. These results use a separate method, population, and period from the original 100-ID benchmark. Neither the replay outcomes nor the historical catalog changed.

## Rebalancing result

The later Lower Manhattan study compared 42 original moves with leaving bikes in place. Eleven helped without any station getting worse, 14 tied, and 17 made service worse at one or more stations. These are historical simulations with matched starting inventory and rider events.

The earlier July 35-ID ordered-policy development evaluation completed with three OPTIMAL solves and zero selected transfers. All three cases matched NO_MOVE outcomes; none demonstrated service improvement. Strict forecast protections fixed 34 stations to their original inventories, and conservation fixed the remaining station. Do not claim fewer failed pickups, fewer blocked returns, revenue improvement or an operational dispatch solution from this evaluation.

## Provenance

The companion [compact receipt](v2_results_receipt.json) records the exact counts, source-report hashes and accepted-manifest fingerprints used for this summary. Documentary reports, plans, failure history and compact evidence under `docs/` and `artifacts/v2/` remain eligible for publication. Full runtime datasets, private manifests and database/accounting originals under excluded storage remain local. A fingerprint identifies retained evidence; it does not make excluded data publicly reproducible or replace a new verification run.

Implementation is in `src/v2/`, with controllers in `scripts/` and synthetic fixtures in `tests/v2/`. Contracts and applicable ADRs are under `docs/`. Do not run historical grant-bound controllers as a fresh experiment without the required inputs and a new bounded authorization.

Public CI deliberately distinguishes legacy unit tests from V2 syntax checks. It does not currently claim to execute the full V2 scientific verification suite. Existing Windows V2 environment pins are retained as a historical lock, not presented as a validated Linux installation recipe.
