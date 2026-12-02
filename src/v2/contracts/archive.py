"""Pinned local source contracts. None of these types grants network access."""

import re
from dataclasses import dataclass, fields
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Limits:
    max_rows: int = 5_000_000
    max_seconds: int = 3600
    max_rss: int = 2 * 1024**3
    max_disk: int = 4 * 1024**3
    min_free: int = 10 * 1024**3
    min_available_start: int = 1024**3
    min_available_runtime: int = 512 * 1024**2
    max_member_bytes: int = 1024**3
    max_uncompressed_bytes: int = 2 * 1024**3
    max_ratio: int = 100
    batch_size: int = 1000

    def __post_init__(self):
        if any(type(getattr(self, f.name)) is not int or getattr(self, f.name) <= 0 for f in fields(self)):
            raise ValueError("limits must be positive integer counts")
        if self.batch_size > self.max_rows:
            raise ValueError("batch size exceeds row ceiling")


def checked_hash(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("SHA-256 must be 64 lowercase hexadecimal characters")
    return value


@dataclass(frozen=True)
class MemberSpec:
    name: str
    size_bytes: int
    sha256: str
    header: tuple[str, ...]


@dataclass(frozen=True)
class ArchiveSpec:
    source_month: str
    path: Path
    source_url: str
    sha256: str
    members: tuple[MemberSpec, ...]

    @classmethod
    def from_dict(cls, value):
        month = value["source_month"]
        if not isinstance(month, str) or not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", month):
            raise ValueError("invalid source month")
        url = urlsplit(value["source_url"])
        if (url.scheme != "https" or url.netloc != "s3.amazonaws.com"
                or not url.path.startswith("/tripdata/") or url.query or url.fragment):
            raise ValueError("registry requires an official credential-free source URL")
        members = []
        for item in value["members"]:
            if (type(item["size_bytes"]) is not int or item["size_bytes"] <= 0
                    or not item["header"] or any(not isinstance(h, str) or not h for h in item["header"])):
                raise ValueError("invalid member metadata")
            members.append(MemberSpec(item["name"], item["size_bytes"], checked_hash(item["sha256"]), tuple(item["header"])))
        if not members:
            raise ValueError("archive requires expected members")
        return cls(month, Path(value["path"]), value["source_url"], checked_hash(value["sha256"]), tuple(members))
