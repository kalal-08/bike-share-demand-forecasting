"""Local pinned archives only; source discovery never implies byte integrity."""

import zipfile
from pathlib import PurePosixPath

from scripts.stage0_audit import digest, validate_member


def audit_archive(spec, limits, guard):
    if digest(spec.path, guard) != spec.sha256:
        raise ValueError("archive hash mismatch")
    expected = {m.name: m for m in spec.members}
    if len(expected) != len(spec.members):
        raise ValueError("duplicate expected member names")
    with zipfile.ZipFile(spec.path) as archive:
        infos = archive.infolist()
        names = [i.filename for i in infos if not i.is_dir()]
        if len(set(names)) != len(names):
            raise ValueError("duplicate ZIP member names")
        for info in infos:
            validate_member(info, max_ratio=limits.max_ratio, max_size=limits.max_member_bytes)
            if info.flag_bits & 1 or (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("encrypted or symbolic-link ZIP member")
            if not info.is_dir() and PurePosixPath(info.filename).suffix.lower() != ".csv":
                raise ValueError("unexpected non-CSV member")
        if set(names) != set(expected):
            raise ValueError("expected member set differs")
        if sum(i.file_size for i in infos) > limits.max_uncompressed_bytes:
            raise ValueError("aggregate uncompressed size limit")
        for info in infos:
            if not info.is_dir() and info.file_size != expected[info.filename].size_bytes:
                raise ValueError("member size mismatch")
    return {"zip_sha256": spec.sha256, "size_bytes": spec.path.stat().st_size,
            "source_month": spec.source_month, "members": names, "status": "PINNED_METADATA_VERIFIED",
            "member_eof_integrity": "NOT_VERIFIED_BY_METADATA_AUDIT"}
