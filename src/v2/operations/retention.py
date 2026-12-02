"""Dry-run inventory restricted to approved Stage 5/6 synthetic test directories."""

import hashlib
import os
from pathlib import Path
from src.v2.data.collections import _safe


def cleanup_plan(root,protected,reserve=None):
    root=Path(root).absolute()
    if root.name not in ('stage5','stage6'):raise ValueError('Stage 5/6 ownership boundary required')
    root=_safe(root,root.parent);protected={Path(p).resolve() for p in protected};files=[];directories=[];retained=[]
    candidates=[]
    batches=('batch1_synthetic_v1','batch2_february_v1','batch3_cached_v1') if root.name=='stage5' else ('batch1_synthetic_v1',)
    for batch in batches:
        folder=root/batch
        if not folder.exists():continue
        candidates.extend([folder/'tests'] if batch=='batch1_synthetic_v1' else sorted(folder.glob('test_*')))
    for candidate in candidates:
        if not candidate.exists():continue
        try:candidate=_safe(candidate,root)
        except ValueError as exc:
            retained.append(dict(path=str(candidate),reason='unsafe fixture retained: '+str(exc)));continue
        if any(p==candidate or p.is_relative_to(candidate) for p in protected):
            retained.append(dict(path=str(candidate),reason='referenced by retained proof'));continue
        for current,children,names in os.walk(candidate,followlinks=False):
            directories.append(str(_safe(current,root)))
            for name in list(children):
                child=Path(current)/name
                if child.is_symlink() or child.is_junction():
                    children.remove(name);retained.append(dict(path=str(child),reason='unsafe fixture retained: reparse point'))
            for name in names:
                path=Path(current)/name
                if path.is_symlink() or path.is_junction():
                    retained.append(dict(path=str(path),reason='unsafe fixture retained: reparse point'));continue
                path=_safe(path,root)
                if not path.is_file():raise ValueError('unknown scratch entry')
                files.append(dict(path=str(path),bytes=path.stat().st_size,owner=root.name.upper()+'_SYNTHETIC_TEST_SCRATCH'))
    if reserve:reserve(2*sum(f['bytes'] for f in files))
    for item in files:item['sha256']=hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()
    return dict(root=str(root),status='DRY_RUN',files=files,directories=sorted(set(directories),key=len,reverse=True),
        bytes=sum(f['bytes'] for f in files),retained=retained,
        protected_policy='Preserve accepted cache/results, sources, code, provenance, grants, failures and proof anchors.')
