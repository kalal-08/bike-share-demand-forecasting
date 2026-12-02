import dataclasses
import hashlib
import zipfile

import pytest


def test_streams_all_members_with_record_provenance(archive_factory, trip):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.zipstream import stream_archive

    raw = archive_factory([("part1.csv", [trip]), ("part2.csv", [dict(trip, ride_id="ride-2")])])
    spec = ArchiveSpec.from_dict(raw)
    reserved, members = [], []
    rows = list(stream_archive(spec, Limits(), reserved.append, lambda: None, members))
    assert [(r["source_member"], r["source_row_number"], r["ride_id"]) for r in rows] == [
        ("part1.csv", 1, "ride-1"), ("part2.csv", 1, "ride-2")]
    assert len(members) == 2 and all(m["eof"] and m["crc_status"] == "PASS" for m in members)
    assert sum(m["parsed_rows"] for m in members) == 2
    assert sum(reserved) >= 2


@pytest.mark.parametrize("name", ["../escape.csv", "/absolute.csv", "C:\\evil.csv", "part.txt"])
def test_refuses_unsafe_or_unexpected_members(archive_factory, trip, name):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.archive import audit_archive

    with pytest.raises(ValueError):
        audit_archive(ArchiveSpec.from_dict(archive_factory([(name, [trip])])), Limits(), lambda: None)


def test_duplicate_names_and_changed_archive_bytes_fail_closed(archive_factory, trip):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.archive import audit_archive

    with pytest.warns(UserWarning):
        raw = archive_factory([("same.csv", [trip]), ("same.csv", [trip])])
    with pytest.raises(ValueError, match="duplicate"):
        audit_archive(ArchiveSpec.from_dict(raw), Limits(), lambda: None)
    raw = archive_factory([("part.csv", [trip])], filename="different.zip")
    raw["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="hash"):
        audit_archive(ArchiveSpec.from_dict(raw), Limits(), lambda: None)


def test_member_limits_and_header_mismatch_prevent_admission(archive_factory, trip):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.archive import audit_archive
    from src.v2.data.zipstream import stream_archive

    raw = archive_factory([("part.csv", [trip])])
    spec = ArchiveSpec.from_dict(raw)
    with pytest.raises(ValueError, match="size|decompression"):
        audit_archive(spec, dataclasses.replace(Limits(), max_member_bytes=10), lambda: None)
    raw["members"][0]["header"] = ["wrong"]
    with pytest.raises(ValueError, match="header|schema"):
        list(stream_archive(ArchiveSpec.from_dict(raw), Limits(), lambda n: None, lambda: None, []))


def test_crc_failure_does_not_mark_member_complete(archive_factory, trip):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.zipstream import stream_archive

    raw = archive_factory([("part.csv", [trip])])
    path = __import__("pathlib").Path(raw["path"])
    payload = bytearray(path.read_bytes())
    # Corrupt the central-directory CRC, leaving the compressed payload readable.
    offset = payload.index(b"PK\x01\x02") + 16
    payload[offset] ^= 1
    path.write_bytes(payload)
    raw["sha256"] = hashlib.sha256(payload).hexdigest()
    completed = []
    with pytest.raises(zipfile.BadZipFile):
        list(stream_archive(ArchiveSpec.from_dict(raw), Limits(), lambda n: None, lambda: None, completed))
    assert completed == []


@pytest.mark.parametrize("bad_tail", [b'"unterminated', b'\xff,broken', b'only,two,columns\n'])
def test_bad_csv_never_receives_complete_member_status(archive_factory, trip, bad_tail):
    from pathlib import Path
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data.zipstream import stream_archive

    raw = archive_factory([("part.csv", [trip])])
    path = Path(raw["path"])
    with zipfile.ZipFile(path) as archive:
        payload = archive.read("part.csv").splitlines(keepends=True)[0] + bad_tail
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("part.csv", payload)
    raw["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    raw["members"][0].update(size_bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
    completed = []
    with pytest.raises((ValueError, UnicodeError, __import__("csv").Error)):
        list(stream_archive(ArchiveSpec.from_dict(raw), Limits(), lambda n: None, lambda: None, completed))
    assert completed == []
