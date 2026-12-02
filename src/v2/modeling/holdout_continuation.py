"""Continue frozen Stage 4 holdouts under separately linked execution authority."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import time
import os
import psutil
from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.modeling.recovery_guard import RecoveryGuard
from src.v2.modeling.full_stage import finish_holdout

class HoldoutContinuationGuard(RecoveryGuard):
    def __init__(self, root, grant_root):
        root=Path(root).resolve(); grant_root=Path(grant_root).resolve()
        grant=json.loads((grant_root/'authorization.json').read_text())
        raw=(root/'authorization.json').read_bytes()
        if grant['status']!='OWNER_APPROVED' or grant['purpose']!='STAGE4_HOLDOUT_CONTINUATION':
            raise ValueError('approved continuation required')
        if hashlib.sha256(raw).hexdigest()!=grant['prior_authorization_sha256']:
            raise ValueError('continuation producer authority differs')
        prior_budget=(grant_root/'prior_budget.json').read_bytes()
        if hashlib.sha256(prior_budget).hexdigest()!=grant['prior_budget_sha256']:
            raise ValueError('prior accounting anchor differs')
        self.auth=json.loads(raw); self.limits=deepcopy(self.auth['limits'])
        self.limits.update(runtime_seconds=grant['runtime_seconds'],hash_bytes=grant['cumulative_hash_bytes'])
        version=grant.get('authorization_version',1)
        expected_runtime=28800 if version==1 else 14400 if version==2 else None
        if grant['runtime_seconds']!=expected_runtime or grant['cumulative_hash_bytes']!=self.auth['limits']['hash_bytes']+8*1024**3:
            raise ValueError('continuation exceeds approved limits')
        if version==2:
            parent=grant['previous_execution_authorization'];path=Path(parent['path']).resolve()
            if not path.is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest()!=parent['sha256']:
                raise ValueError('execution parent differs')
            prior_grant=json.loads(path.read_text())
            if (prior_grant['prior_authorization_sha256']!=grant['prior_authorization_sha256']
                    or prior_grant['cumulative_hash_bytes']!=grant['cumulative_hash_bytes']
                    or grant['additional_hash_bytes']!=0):
                raise ValueError('execution parent limits differ')
        self.execution_root=grant_root
        elapsed=time.time()-grant['created_epoch']
        if not 0<=elapsed<grant['runtime_seconds']: raise ValueError('continuation expired')
        if psutil.virtual_memory().available<self.limits['min_before_ram']: raise ValueError('launch RAM reserve')
        self.budget_path=root/'budget.json';self.budget=json.loads(self.budget_path.read_text())
        prior=json.loads(prior_budget)
        if self.budget['authorization_sha256']!=grant['prior_authorization_sha256'] or any(self.budget['counters'].get(k,0)<v for k,v in prior['counters'].items()):
            raise ValueError('inherited accounting differs')
        previous=Path('data/v2/stage4/full_stage_20261102_v1').resolve()
        ResourceGuard.__init__(self,root,max_seconds=grant['runtime_seconds'],max_rss=self.limits['max_rss'],max_disk=self.limits['max_disk'],min_free=self.limits['min_free'],min_available_ram=self.limits['min_available_ram'],extra_files=tuple(p for p in previous.rglob('*') if p.is_file()))
        self.started-=elapsed

def retire_dead_lock(lease,grant_root,authority):
    owner=json.loads(lease.read_text())
    if (owner.get('grant')!=authority or type(owner.get('pid')) is not int
            or not isinstance(owner.get('created'),(int,float))):raise ValueError('unknown lock owner')
    try:
        if psutil.Process(owner['pid']).create_time()==owner['created']: raise ValueError('worker still active')
    except psutil.NoSuchProcess: pass
    retired=grant_root/f'prior_full_stage_{time.time_ns()}.lock.json'
    lease.rename(retired);return retired


def run(root='data/v2/stage4/recovery_20261104_v1',grant_root=None):
    root=Path(root).resolve();grant_root=Path(grant_root).resolve() if grant_root is not None else root/'continuation_20261105_v1'
    guard=HoldoutContinuationGuard(root,grant_root)
    frozen=json.loads((grant_root/'execution_frozen.json').read_text())
    if frozen['authorization_sha256']!=hashlib.sha256((grant_root/'authorization.json').read_bytes()).hexdigest():
        raise ValueError('execution authorization differs')
    for name,expected in frozen['code'].items():
        if hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('frozen continuation code differs')
    lease=root/'full_stage.lock'
    decisions={}
    for phase in ('selection','predictor'):
        path=root/('frozen_'+phase+'.json');value=json.loads(path.read_text())
        if value['authorization_sha256']!=guard.budget['authorization_sha256']: raise ValueError('frozen authority differs')
        decisions[phase]=guard.pin(path)
    selection=json.loads(guard.authenticate(json.loads((root/'frozen_selection.json').read_text())['payload']['report'],root).read_text())
    models=json.loads((root/'frozen_predictor.json').read_text())['payload']['models']
    for pin in models.values(): guard.authenticate(pin,root)
    retire_dead_lock(lease,grant_root,guard.budget['authorization_sha256'])
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),grant=guard.budget['authorization_sha256']),stream)
        stream.flush();os.fsync(stream.fileno())
    def progress(phase,**details):
        guard.check();save_json(root/'holdout_progress.json',dict(phase=phase,elapsed_seconds=time.monotonic()-guard.started,counters=guard.budget['counters'],**details));print(phase,details,flush=True)
    guard.start()
    try:
        return finish_holdout(guard,decisions,models,selection,{'validation_selection.json':root/'validation/selection.json',**{d+'_model.joblib':p['path'] for d,p in models.items()}},progress,time.monotonic())
    except BaseException as exc:
        save_json(grant_root/f'failed_continuation_{time.time_ns()}.json',dict(reason=str(exc),counters=deepcopy(guard.budget['counters'])))
        raise
    finally:
        guard.stop();lease.rename(grant_root/('owner_'+str(time.time_ns())+'.json'))
