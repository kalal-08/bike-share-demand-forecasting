# Citi Bike Forecasting & Rebalancing

An end-to-end data science project that forecasts hourly bike pickups and returns, then tests which station transfers improve rider service.

**[Live demo](https://bike-rebalance.urvilkalal07.workers.dev/)**

| Layer | Stack |
| --- | --- |
| Data processing | Python, SQL, DuckDB, Parquet |
| Forecasting and simulation | scikit-learn, weekly baselines, Python replay engine |
| Web and delivery | HTML, CSS, JavaScript, MapLibre, Cloudflare Workers |

## Problem statement

A station can run out of bikes when pickups cluster, while a nearby station fills up and cannot accept returns. Moving bikes may free docks at the loading station and supply bikes at the receiving station, but it can also create a new shortage. The project asks two questions. How many pickups and returns should we expect over the next 24 hours? Given those forecasts, would a proposed transfer improve service compared with leaving bikes in place?

## Analytical architecture

```mermaid
flowchart LR
    A["Monthly Citi Bike trip archives"] --> B["Validate and aggregate<br/>Hourly pickups and returns by station"]
    B --> C["Forecast<br/>24 hourly leads in both directions"]
    C --> D["Evaluate transfers<br/>Matched historical replays"]
    B --> E["Versioned web exports<br/>Cloudflare Workers"]
    D --> E
```

The analytical pipeline runs in Python and SQL. The site reads prepared history, station location, and replay files from Cloudflare. Visitors can compare two stations in **Explore**, inspect tested transfers in **Scenarios**, and review forecast accuracy and replay outcomes in **Results**.

## Approach and solution

1. **Build hourly station activity.** Use the station ID and timestamp at each trip endpoint to count pickups and returns separately. Preserve recorded zeros and mark unavailable observations. Use source-reported locations where monthly coordinates are available.
2. **Forecast both sides of demand.** Generate 24 hourly estimates from data available at the forecast start. Evaluate on later dates against a matched weekly baseline. The original 100-ID model benchmark and the study for 2,097 additional IDs have separate methods and evaluation windows.
3. **Test the operator decision.** Use forecast demand, starting bikes and available docks to screen feasible transfers. Replay the same offered rider trips from the same starting inventory under two policies, leaving bikes in place or testing the transfer. A move qualifies only if at least one station improves and neither failure measure increases at any participating station.

## Results

| Measure | Outcome |
| --- | --- |
| Historical data | **92,085,994** source trip records processed across **24 months** (Oct 2024–Sep 2026), covering **2,674** recorded station IDs |
| Forecast coverage | **2,197 IDs** across both studies. For the 2,097 additional IDs, **1,496,108 of 1,530,810** station-date selections (**97.7%**) had all 24 leads in both directions. |
| Forecast accuracy | For the 2,097 additional IDs, mean absolute hourly error fell **10.8%** for pickups (1.280 → 1.142) and **10.1%** for returns (1.284 → 1.155) against the matched weekly baseline. |
| Rebalancing | **181** historical comparisons across **79 dates and 10 areas**. **53** helped without station harm, **94** tied, and **34** made at least one station worse. |

**April 20, 2026 example.** In a 21-station replay, moving one bike reduced failed pickups from **208 to 207** out of 5,036 attempts and blocked returns from **16 to 15** out of 4,804 attempts. No participating station got worse. Across the catalog, the 128 ties and harmful cases supported leaving bikes in place. The replay measures simulated rider outcomes.

## Evidence and repository structure

| Path | Contents |
| --- | --- |
| [`src/v2/`](src/v2/) | Data processing, [forecasting](src/v2/forecasting/), modeling and [rebalancing](src/v2/operations/) |
| [`src/`](src/) and [`sql/`](sql/) | Original Python–PostgreSQL pipeline, [V1 study](docs/V1_REFERENCE.md), and [V1 figures](outputs/figures/) |
| [`site/`](site/) | Standalone preview with sample data |
| [`scripts/`](scripts/), [`tests/`](tests/), and [GitHub Actions](.github/workflows/tests.yml) | Execution tools, regression tests, and CI |
| [`configs/v2/`](configs/v2/) and [`requirements.txt`](requirements.txt) | V2 source and run settings, plus Python dependencies |
| [`docs/results/`](docs/results/) | [Forecast evaluation](docs/results/V2_RESULTS.md) and [metrics receipt](docs/results/v2_results_receipt.json) |
| [`docs/`](docs/) and [`artifacts/v2/`](artifacts/v2/) | [V2 implementation plan](docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md), [architecture decisions](docs/adr/), and [replay evidence](artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_completion.md) |

To run the sample site, use `python -m http.server 8000 --directory site` and open `localhost:8000` in your browser. The live site uses a separate package with the history and replay exports. Raw trip archives, bulk exports and private inventory files are excluded from the repository.

Data from [Citi Bike System Data](https://citibikenyc.com/system-data). Project code is licensed under the [MIT License](LICENSE).
