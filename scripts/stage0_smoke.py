"""Isolated V2 dependency smoke and bounded columnar benchmark, not a model run."""

import importlib.metadata
import json
import platform
import subprocess
import time
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import polars as pl
import psutil
import pyarrow
from ortools.sat.python import cp_model
from pydantic import BaseModel
from sklearn.linear_model import PoissonRegressor

from scripts.stage0_audit import OUT, PRIVATE, digest, reserve_parse_rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    process = psutil.Process()
    packages = ["polars", "duckdb", "pyarrow", "ortools", "scikit-learn", "pydantic", "numpy", "pandas", "tzdata", "psutil"]
    versions = {name: importlib.metadata.version(name) for name in packages}
    model = cp_model.CpModel()
    move = model.new_int_var(0, 3, "move")
    model.add(move <= 5)
    model.maximize(move)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    assert status == cp_model.OPTIMAL and solver.value(move) == 3
    prediction = PoissonRegressor().fit(np.array([[0], [1], [2]]), np.array([0, 1, 2])).predict([[1]])
    assert np.isfinite(prediction).all()

    class Probe(BaseModel):
        move: int

    assert Probe(move=3).model_dump() == {"move": 3}
    pl.DataFrame({"n": [1, 2, 3]}).write_parquet(PRIVATE / "dependency_probe.parquet")
    assert duckdb.sql(f"SELECT sum(n) FROM read_parquet('{(PRIVATE / 'dependency_probe.parquet').as_posix()}')").fetchone()[0] == 6
    report = {
        "python": platform.python_version(), "platform": platform.platform(), "packages": versions,
        "ortools_toy_status": "OPTIMAL", "ortools_toy_bikes_moved": 3,
        "sklearn_tiny_fit": "PASS", "pydantic": "PASS", "parquet_duckdb": "PASS",
        "smoke_seconds": time.perf_counter() - start,
        "ci_linux_integrated_set": "NOT_VERIFIED",
        "physical_cores": psutil.cpu_count(logical=False), "logical_cores": psutil.cpu_count(),
        "ram_bytes": psutil.virtual_memory().total, "available_ram_bytes": psutil.virtual_memory().available,
    }
    (OUT / "dependency_compatibility.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lock = subprocess.run([__import__("sys").executable, "-m", "pip", "freeze"], capture_output=True, text=True, check=True).stdout
    (OUT / "requirements-v2-windows-py313.lock.txt").write_text(lock, encoding="utf-8")
    sample = next(PRIVATE.glob("*-sample.csv"), None)
    if sample:
        # Reuse the same previously inspected rows; no additional archive rows.
        # A slice benchmark is not a full-member throughput or memory proof.
        measurements = []
        frames = []
        reserve_parse_rows(40000)
        for engine in ("pandas", "polars"):
            t0 = time.perf_counter()
            if engine == "pandas":
                frame = pd.read_csv(sample, nrows=20000, dtype=str, keep_default_na=False)
                counts = frame.groupby("start_station_id").size().to_dict()
            else:
                frame = pl.read_csv(sample, n_rows=20000, infer_schema=False, null_values=None).fill_null("")
                counts = dict(frame.group_by("start_station_id").len().iter_rows())
                frame.write_parquet(PRIVATE / "sample_benchmark.parquet")
            frames.append(counts)
            measurements.append({"engine": engine, "rows": len(frame), "seconds": time.perf_counter() - t0,
                                 "rss_bytes_after": process.memory_info().rss})
        assert frames[0] == frames[1]
        parquet = PRIVATE / "sample_benchmark.parquet"
        assert duckdb.sql(f"SELECT count(*) FROM read_parquet('{parquet.as_posix()}')").fetchone()[0] == 20000
        result = {"scope": "20000-row reused sample, not representative full-member benchmark",
                  "source_sample_sha256": digest(sample, lambda: None), "measurements": measurements,
                  "station_count_reconciliation": "PASS", "parquet_bytes": parquet.stat().st_size,
                  "peak_rss_bytes_process": process.memory_info().peak_wset,
                  "full_member_benchmark": "NOT_VERIFIED", "postgres_ingestion_benchmark": "NOT_RUN",
                  "strategy": "Local Parquet plus Polars/DuckDB feasible on slice; Spark not justified"}
        (OUT / "runtime_memory_disk_benchmark.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
