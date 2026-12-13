"""Small source-independent archives; never read a real trip file in pytest."""

import csv
import hashlib
import io
import zipfile

import pytest


HEADER = ["ride_id", "rideable_type", "started_at", "ended_at", "start_station_name",
          "start_station_id", "end_station_name", "end_station_id", "start_lat",
          "start_lng", "end_lat", "end_lng", "member_casual"]


@pytest.fixture
def trip():
    return dict(zip(HEADER, ["ride-1", "classic_bike", "2026-04-15 08:00:00",
                            "2026-04-15 08:10:00", "Station A", "A.01", "Station B",
                            "B.02", "40.7", "-74.0", "40.8", "-73.9", "member"]))


@pytest.fixture
def archive_factory(tmp_path):
    def make(members, month="2026-04", filename="source.zip", header=HEADER):
        path = tmp_path / filename
        specs = []
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, rows in members:
                text = io.StringIO(newline="")
                writer = csv.DictWriter(text, fieldnames=header)
                writer.writeheader()
                writer.writerows(rows)
                payload = text.getvalue().encode("utf-8")
                archive.writestr(name, payload)
                specs.append({"name": name, "size_bytes": len(payload),
                              "sha256": hashlib.sha256(payload).hexdigest(), "header": list(header)})
        return {"source_month": month, "path": str(path),
                "source_url": f"https://s3.amazonaws.com/tripdata/{month.replace('-', '')}-citibike-tripdata.zip",
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "members": specs}
    return make
