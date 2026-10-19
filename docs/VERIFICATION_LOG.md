# Stage 0 verification log

Date: 2026-10-20. Commands below were executed from the repository root unless noted. Reports contain observed outcomes; future commands are not passes.

- `git status --short --branch`: clean V1 `main` before work.
- `git switch -c stage/0-admission`: succeeded; base `89fa8ff7f5b5b2fe4e03be536cbbb890596a9772`.
- `.venv/Scripts/python.exe -m pytest -q`: initial V1 13 passed.
- `.venv/Scripts/python.exe -m pip check`: no broken requirements.
- `py -0p`, `node --version`, `npm --version`, `git --version`: Python installations listed; Node v24.16.0, npm 11.13.0, Git 2.51.2.windows.1 observed.
- `Get-CimInstance Win32_Processor`, `Win32_ComputerSystem`, `Get-PSDrive C`: Ryzen 5 7530U, 6 physical / 12 logical cores, 25,032,716,288 bytes RAM; approximately 140 GB free before installation/source work.
- Python 3.13 `-m venv .venv-v2`, then local pip install of Polars/DuckDB/PyArrow/OR-Tools/scikit-learn/Pydantic/tzdata/psutil/pytest/pandas: succeeded. Exact versions and transitive lock are in Stage 0 artifacts. No global install.
- `.venv-v2/Scripts/python.exe -m scripts.stage0_smoke`: dependency smoke passed; CP-SAT toy optimum 3, Parquet/DuckDB sum 6, Pydantic and tiny sklearn fit passed. This is not a forecasting experiment or real-source end-to-end proof.
- `.venv-v2/Scripts/python.exe -m pip check`: no broken requirements.
- Read-only SQL transaction: PostgreSQL 18.4 reachable; V1 tables `trips`, `station_hourly_demand`, `top_stations_train` present. No counts or model metrics reproduced.
- Public GitHub API reads: repository public; V1 workflow run 32572302548 completed successfully at base SHA. No new CI run triggered.
- Focused Stage 0 tests initially failed collection because the new audit module did not yet exist; after implementation, 6 passed. Added cumulative-budget guard test: 7 passed.
- Initial full November download was interrupted after lack of prompt progress. The partial bytes are retained locally, and the complete declared request size is conservatively reserved in `source_budget.json`. A diagnostic range probe received 16,384 bytes. Subsequent source access uses sequential bounded ranges and durable pre-request reservations.

Rulings: explicit owner request overrides redundant clone/worktree scaffolding. Representative samples cannot close exhaustive integrity gates. Unknown source timezone blocks a claimed real-source UTC spike; dependency toys are reported separately. All raw sample storage is local-only.

## Final checks and admission

- Bounded ranged source attempt: exit 1, TimeoutError, 172.67 seconds, 94,851,690 bytes written. No complete new archive was admitted. Final conservative source reservation is 767,842,764 bytes out of 2,147,483,648; actual retained source/probe bytes total 487,035,498. Initial live file-size readings were stale; corrected retained-byte counts are in source_attempts.json.
- Cached April archive inspection: four CSV member CRC and SHA-256 checks passed, local ZIP SHA-256 recorded, official listing length reconciled. Runtime 17.43 seconds. Retained sample 250,000 rows; conservatively reserve 250,001 for the pre-review off-by-one iterator. Authentic DST sample and source timezone remain NOT_VERIFIED.
- Columnar slice smoke: Pandas and Polars reconcile on the same 20,000 source rows; DuckDB reads 20,000 Parquet rows. The two rereads reserve 40,000 rows, cumulative 290,001 out of 500,000. This is not the required representative full-member benchmark.
- Read-only final reviewer found four Important resource-bound issues. Fixed exact iterator bounds (regression failed then passed), durable parse reservations, projected disk checks and external wall-clock watchdog. Added tests for repeat row-budget calls, pending writes and a deliberately stalled subprocess killed at its deadline. No second review was claimed.
- `.venv/Scripts/python.exe -m pytest -q`: 24 passed.
- Original V1 five-file suite: 13 passed.
- `.venv-v2/Scripts/python.exe -m pytest tests/test_stage0_audit.py -q`: 11 passed.
- Both environment `pip check` runs: no broken requirements.
- `git diff --check`: passed.

Final admission decision: BLOCKED. Stage 1 cannot begin until representative DST/time evidence, cohort adequacy and bounded real-source spike gates are closed. Exhaustive admitted-archive integrity remains a separate Stage 1-to-modeling gate. No Stage 1 implementation, push or deployment occurred.
