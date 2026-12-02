"""Authenticate Stage 4 bundles; artifact acceptance is not a scientific PASS."""

from copy import deepcopy
import json
import os
from pathlib import Path
import re
import time

import psutil

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _safe
from src.v2.data.station_hour import contract_hash


def _version(guard, version):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', version):
        raise ValueError('invalid version')
    return _safe(guard.path/version, guard.path)


def publish_bundle(guard, version, outputs, lineage):
    """Publish already-written owned outputs, reusing durable hash checkpoints."""
    if not outputs or not lineage or any(Path(n).name != n for n in outputs):
        raise ValueError('named outputs and lineage required')
    paths={name:str(_safe(path,guard.path)) for name,path in outputs.items()}
    key=contract_hash(dict(lineage=lineage,paths=paths,grant=guard.budget['authorization_sha256']))
    work=_version(guard,version);work.mkdir(exist_ok=True)
    lease=work/'writer.lock';manifest=work/'manifest.json';descriptor=work/'descriptor.json'
    owner=dict(pid=os.getpid(),created=psutil.Process().create_time(),grant=guard.budget['authorization_sha256'])
    with lease.open('x') as stream:
        json.dump(owner,stream);stream.flush();os.fsync(stream.fileno())
    try:
        guard.check()
        if descriptor.exists():
            state=json.loads(descriptor.read_text())
            if state['input_key']!=key: raise ValueError('immutable bundle differs')
            for pin in state['outputs'].values(): guard.authenticate(pin,guard.path)
        else:
            if manifest.exists(): raise ValueError('manifest lacks durable descriptor')
            state=dict(input_key=key,lineage=lineage,authorization_sha256=guard.budget['authorization_sha256'],
                       scope=guard.auth['scope'],status='ACCEPTED_ARTIFACTS_NOT_STAGE4_PASS',outputs={})
            save_json(descriptor,state)
        for name,path in paths.items():
            if name not in state['outputs']:
                state['outputs'][name]=guard.pin(path);save_json(descriptor,state)
        verification=work/'verification.json'
        proof=dict(status='PASS_HASHED_OUTPUTS',input_key=key,outputs=state['outputs'])
        if verification.exists():
            if json.loads(verification.read_text()) != proof: raise ValueError('verification checkpoint differs')
        else: save_json(verification,proof)
        state['verification']=guard.pin(verification);save_json(descriptor,state)
        if manifest.exists():
            if json.loads(manifest.read_text()) != state: raise ValueError('immutable manifest differs')
        else: save_json(manifest,state)
        ref=guard.pin(manifest)
        prior=deepcopy(guard.budget)
        existing=guard.budget['accepted_versions'].get(version)
        if existing is not None and existing != ref: raise ValueError('accepted registry differs')
        guard.budget['accepted_versions'][version]=ref
        save_json(guard.budget_path,guard.budget,expected=prior)
    finally:
        lease.rename(work/f'owner_{time.time_ns()}.json')
    return ref


def read_bundle(guard, ref, *, producer_root=None,members=None):
    root=Path(producer_root).resolve() if producer_root is not None else guard.path
    if root!=guard.path and (root!=Path(guard.auth['input_root']).resolve() or guard.auth.get('bundle')!=ref):
        raise ValueError('bundle lacks consumer authorization')
    path=guard.authenticate(ref,root)
    state=json.loads(path.read_text())
    approved=guard.auth.get('bundle_members')
    if approved is not None and members is None:raise ValueError('consumer grant requires named member selection')
    if members is not None:
        if (not isinstance(members,(list,tuple)) or not members or len(set(members))!=len(members)
                or any(not isinstance(n,str) or Path(n).name!=n or n not in state['outputs'] for n in members)):
            raise ValueError('invalid selected bundle members')
        if root!=guard.path and (not isinstance(approved,(list,tuple)) or not set(members)<=set(approved)):
            raise ValueError('selected members lack consumer authorization')
    producer=json.loads((root/'budget.json').read_text())
    guard.authenticate(dict(path=str(root/'authorization.json'),sha256=state['authorization_sha256']),root)
    if ((path.parent/'writer.lock').exists() or producer['accepted_versions'].get(path.parent.name)!=ref
            or state['authorization_sha256']!=producer['authorization_sha256']):
        raise ValueError('bundle is not accepted under this grant')
    proof=json.loads(guard.authenticate(state['verification'],root).read_text())
    if proof != dict(status='PASS_HASHED_OUTPUTS',input_key=state['input_key'],outputs=state['outputs']):
        raise ValueError('bundle verification differs')
    for name,pin in state['outputs'].items():
        if members is None or name in members:guard.authenticate(pin,root)
    return state


def recover_bundle_lock(guard, version):
    """Retire only a proven-dead writer owned by this same authorization."""
    work=_version(guard,version);lease=work/'writer.lock';owner=json.loads(lease.read_text())
    if (owner.get('grant')!=guard.budget['authorization_sha256'] or type(owner.get('pid')) is not int
            or not isinstance(owner.get('created'),(int,float))):
        raise ValueError('unknown publication owner')
    try:
        if psutil.Process(owner['pid']).create_time()==owner['created']:
            raise RuntimeError('publication owner is still live')
    except psutil.NoSuchProcess:
        pass
    guard.check()
    lease.rename(work/f'recovered_owner_{time.time_ns()}.json')
