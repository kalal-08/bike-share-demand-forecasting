# Citi Bike Forecasting & Rebalancing

**[Open the live demo](https://bike-rebalance.urvilkalal07.workers.dev/)**

Forecast hourly bike pickups and returns, then test whether moving bikes would help riders find a bike or an empty dock.

**Stack** · Python, SQL, DuckDB, Parquet, scikit-learn, HTML/CSS/JavaScript, MapLibre, Cloudflare Workers

## Results at a glance

| What we measured | Result |
| --- | --- |
| Trip history | **92,085,994 source trip records** from October 2024 through September 2026, covering **2,674 recorded station IDs** |
| Forecast coverage | **2,197 IDs** across two studies. For the 2,097 IDs in the expansion, **97.7%** of 1,530,810 scheduled station-date forecasts had all 24 hourly leads for both pickups and returns. |
| Forecast accuracy | On the expansion’s matched evaluation, average hourly error fell **10.8% for pickups** and **10.1% for returns** versus a weekly baseline. |
| Rebalancing | **181 historical comparisons** across 79 dates and 10 areas. **53** moves helped without worsening service at any station. The **94 ties** and **34 cases with worse service** favored leaving bikes in place. |

The historical catalog includes every recorded ID in the processed snapshots. Forecast coverage counts IDs eligible under the two study protocols. The accuracy gains above apply to the 2,097-ID expansion. The [V2 results report](docs/results/V2_RESULTS.md) gives the original 100-ID benchmark and both evaluation scopes.

## The problem

When riders leave one station in quick succession, the next rider can arrive to find it empty. At a busy destination, riders may arrive to find every dock full. Moving bikes can help at one stop and create a shortage at another. The project forecasts both kinds of demand and tests whether a specific transfer is worth making.

## How it works

```mermaid
flowchart LR
    A["Monthly trip records"] --> B["Hourly station activity"]
    B --> C["24-hour pickup and return forecasts"]
    C --> D["Matched transfer simulations"]
    B --> E["Live dashboard"]
    D --> E
```

1. **Build hourly activity.** Group usable trip endpoints by recorded station ID and hour. Count pickups and returns separately and distinguish recorded zeros from missing observations.
2. **Forecast the next 24 hours.** Use information available at the forecast start and evaluate against a weekly baseline on matched observations.
3. **Test a transfer.** Screen feasible moves using forecast activity, available bikes and empty docks. Replay the same starting inventory and offered rider trips with and without the move. A move qualifies when at least one station improves and neither failed pickups nor blocked returns increase at any station.

In the April 20 example, moving one bike in a 21-station replay reduced failed pickups from **208 to 207** out of 5,036 attempts and blocked returns from **16 to 15** out of 4,804 attempts. No station got worse. The comparisons measure historical simulation outcomes. Live dispatch gains remain unverified.

## What you can explore

**Explore** compares recorded hourly activity at two stations over 730 dates, with historical map positions where available. **Scenarios** shows saved transfer decisions and truck stops. **Results** summarizes forecast accuracy and replay outcomes.

Wrangler deploys the dashboard and its prepared exports as **Cloudflare Workers Static Assets**. The public repository holds the analysis code, tests, and curated evidence. Raw trips, bulk deployment exports, and private inventory packs stay outside GitHub.

## From raw data to release

V1 established the Python–PostgreSQL pipeline. It removed 512 duplicate ride IDs and built 43,680 station-hour observations. Random Forest reduced validation WAPE by 16.9% for pickups and 17.9% for returns versus Seasonal Naive. [V1 study](docs/V1_REFERENCE.md)

V2 took the full monthly ZIP collection through source checks, canonical Parquet, hourly station counts, forecasting, matched replays, and prepared web exports. The [stage plan](docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md) records the design. The links below point to the work and evidence retained in this repo.

| Stage | What we delivered | Code or evidence |
| --- | --- | --- |
| 0 · Source checks | Audited the source archive and verified the ingestion workflow on a bounded April sample. | [Audit script](scripts/stage0_audit.py) |
| 1 · Raw to canonical | Parsed monthly ZIPs into Parquet, preserved source lineage and reconciled record counts across 24 months. | [Ingestion closeout](artifacts/v2/ingest/stage1_closure_report.md) |
| 2 · Hourly data | Built the recorded-ID catalog and UTC pickup and return counts, preserving missing hours separately from observed zeros. | [Hourly processing](scripts/stage2_repair_v3.py) · [Closure receipt](artifacts/v2/stage2/stage2_v3_closure.json) |
| 3 · Forecast inputs | Built past-only features, fixed forecast start times, and matched weekly baselines. | [Forecast code](src/v2/forecasting/) · [Origin review](artifacts/v2/stage3/two_origin_review.md) |
| 4 · Forecast evaluation | Benchmarked 100 IDs on a frozen holdout, then evaluated a separate expansion for 2,097 IDs. | [Holdout report](artifacts/v2/stage4/completion_report.md) · [Expansion results](docs/results/V2_RESULTS.md) |
| 5 · Replay engine | Built a deterministic inventory replay and verified 12 synthetic stock and capacity cases. | [Replay scripts](scripts/stage5_complete.py) · [Sensitivity report](artifacts/v2/stage5/completion_report.md) |
| 6 · Transfer planning | Tested constrained transfers against leaving bikes in place. Early runs cut blocked returns but sometimes worsened pickups, motivating separate safeguards. | [Policy grid](scripts/stage6_grid.py) · [Paired evaluation](artifacts/v2/stage6/batch3_report.md) |
| 7 · Dashboard and scenarios | Built historical activity exports and a four-section dashboard with the 181 verified comparisons. | [History export](scripts/stage7_history_full.py) · [Replay handoff](artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_completion.md) |
| 8 · Public release | Verified the public package, retained evidence, and shipped the static dashboard and prepared exports with Wrangler. | [Release review](docs/PUBLIC_RELEASE_REVIEW.md) |

## Repository and evidence

| Where to look | What’s there |
| --- | --- |
| [V2 analysis](src/v2/) | Data processing, forecasting, and rebalancing code |
| [V1 study](docs/V1_REFERENCE.md) | Original PostgreSQL forecasting pipeline, with [SQL](sql/) and [evaluation figures](outputs/figures/) |
| [Results report](docs/results/V2_RESULTS.md) · [Metrics receipt](docs/results/v2_final_results_receipt.json) | Coverage, evaluation methods, and verified results |
| [Architecture decisions](docs/adr/) · [Research evidence](artifacts/v2/) | Study design, assumptions, and retained evidence |
| [Scripts](scripts/) · [Tests](tests/) · [CI](.github/workflows/tests.yml) | Pipeline entry points and automated checks |

Source data from [Citi Bike System Data](https://citibikenyc.com/system-data). Project code is under the [MIT License](LICENSE).
