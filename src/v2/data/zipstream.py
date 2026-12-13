"""Reserve records before CSV decoding; no member is complete until verified EOF."""

import csv
import io
import zipfile

from scripts.stage0_snapshot import HashingReader
from src.v2.data.archive import audit_archive


HEADER = ("ride_id", "rideable_type", "started_at", "ended_at", "start_station_name",
          "start_station_id", "end_station_name", "end_station_id", "start_lat", "start_lng",
          "end_lat", "end_lng", "member_casual")


def stream_archive(spec, limits, reserve, guard, completed):
    audit_archive(spec, limits, guard)
    with zipfile.ZipFile(spec.path) as archive:
        for member in spec.members:
            count = allowance = 0
            with archive.open(member.name) as source:
                hashed = HashingReader(source)
                with io.TextIOWrapper(io.BufferedReader(hashed), encoding="utf-8-sig", newline="") as text:
                    reader = csv.DictReader(text, strict=True)
                    if tuple(reader.fieldnames or ()) != member.header or member.header != HEADER:
                        raise ValueError("unapproved CSV header/schema; explicit adapter required")
                    while True:
                        if not allowance:
                            guard()
                            reserve(limits.batch_size)
                            allowance = limits.batch_size
                        try:
                            row = next(reader)
                        except StopIteration:
                            break
                        allowance -= 1
                        count += 1
                        if None in row or any(v is None for v in row.values()):
                            raise ValueError("malformed CSV structure; source completeness is unresolved")
                        yield dict(row, source_member=member.name, source_row_number=count,
                                   source_member_sha256=member.sha256)
                    if hashed.bytes != member.size_bytes or hashed.sha.hexdigest() != member.sha256:
                        raise ValueError("member bytes/hash mismatch")
            completed.append({"member": member.name, "parsed_rows": count, "bytes": hashed.bytes,
                              "sha256": hashed.sha.hexdigest(), "crc_status": "PASS", "eof": True})
