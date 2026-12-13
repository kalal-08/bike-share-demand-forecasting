"""Non-mutating cleanup proposals; this module deliberately has no deletion API."""

import json
from pathlib import Path

from src.v2.data.collections import _safe


def cleanup_dry_run(root,candidates,evidence):
    """Report explicit candidates; a caller-provided evidence list is not a deletion grant."""
    root = Path(root).resolve()
    dependencies = set()
    def collect(value,base):
        if isinstance(value,dict):
            for key,item in value.items():
                if key != 'root':
                    collect(key,base); collect(item,base)
        elif isinstance(value,list):
            for item in value:
                collect(item,base)
        elif isinstance(value,str):
            path = Path(value)
            if not path.is_absolute():
                path = base/path
            if path.exists() and path.resolve().is_relative_to(root):
                dependencies.add(path.resolve())
    for receipt in evidence:
        receipt = Path(receipt).resolve()
        dependencies.add(receipt)
        collect(json.loads(receipt.read_text()),receipt.parent)
    result=[]
    for candidate in candidates:
        path = _safe(candidate,root)
        if path==root or path.is_dir():
            raise ValueError('cleanup requires exact file paths within boundary')
        protected = any(path==p or path.is_relative_to(p) or p.is_relative_to(path) for p in dependencies)
        status = ('KEEP_DEPENDENCY' if protected else 'ABSENT_NO_ACTION' if not path.exists()
                  else 'REQUIRES_APPROVAL_AND_READER_CHECK')
        result.append(dict(path=str(path),bytes=path.stat().st_size if path.exists() else 0,
            classification=status,deletion_authorized=False,dependency_census_complete=False))
    return result
