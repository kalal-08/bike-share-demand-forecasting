# Security and tool inventory

Stage 0 uses standard-library HTTP/ZIP/hash tools and a separate repository-local `.venv-v2`. Existing `.venv`, V1 dependencies, PostgreSQL tables and CI workflow remain intact. No global package, PATH, profile or agent configuration changed.

Source downloads are opt-in, sequential and bounded. Range requests reserve their complete requested byte size before transmission; failed reservations are not refunded. Unsafe member paths, oversized members and decompression ratios are rejected. Partial files are retained locally for diagnosis rather than silently overwritten. Credentials are not written to reports. No new API key is required for Citi Bike archives.

Ignored local material: `.venv-v2/`, `data/v2/`, `artifacts/v2/stage0/private/`, Parquet/DuckDB/dump files, existing `.env`. Existing approved V1 CSV exception is preserved. Before commit, explicitly stage safe source files and small metadata only; inspect the index for raw data, secrets and oversized artifacts.

Local Git and Node/npm available. GitHub public REST reads worked; authenticated branch permissions and secrets/billing settings are NOT_VERIFIED. No redundant GitHub tool installation. No CI workflow added or manually triggered. Existing V1 workflow status is recorded in `official_sources.json`.

PostgreSQL inspection used a read-only transaction and system catalog SELECTs. No migrations, data writes or ingestion benchmarks against the existing database. A separate disposable database would require a separately authorized scope.

Dependency compatibility is not a security audit. pip-audit, npm audit and a complete vulnerability database check are NOT_RUN; V2 is not released. No frontend dependencies installed before Stage 7. Package versions are frozen from the actually installed Windows Python 3.13 environment, not asserted portable across Linux/WSL.
