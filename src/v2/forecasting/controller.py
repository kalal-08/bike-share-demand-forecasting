"""Shared cumulative authority for sequential Stage 3 partitions."""

from copy import deepcopy
from datetime import timedelta
import hashlib
import json
from pathlib import Path
import time
import os
import math

import psutil

from scripts.stage0_snapshot import save_json
from src.v2.forecasting.folds import hour
from src.v2.forecasting.artifacts import Stage3Guard, code_hashes
from src.v2.data.station_hour import contract_hash


class AggregateBudget:
    def __init__(self, root):
        self.root=Path(root).resolve()
        raw=(self.root/'authorization.json').read_bytes()
        self.auth=json.loads(raw)
        self.path=self.root/'aggregate_budget.json'
        key=hashlib.sha256(raw).hexdigest()
        if self.path.exists():
            self.state=json.loads(self.path.read_text())
            if self.state['authorization_sha256']!=key:
                raise ValueError('global authorization changed')
        else:
            self.state=dict(authorization_sha256=key,counters={},accepted_partitions={},retained_bytes=0)
            with self.path.open('x') as stream:json.dump(self.state,stream)

    def check_time(self):
        if time.time()-self.auth['created_epoch']>=self.auth['limits']['runtime_seconds']:
            raise RuntimeError('global runtime ceiling')

    def reserve(self,name,amount):
        self.check_time()
        if type(amount) is not int or amount<0:
            raise ValueError('nonnegative integer reservation required')
        if self.state['counters'].get(name,0)+amount>self.auth['limits'][name]:
            raise RuntimeError('global '+name+' ceiling')
        previous=deepcopy(self.state)
        self.state['counters'][name]=self.state['counters'].get(name,0)+amount
        self.state['elapsed_seconds']=time.time()-self.auth['created_epoch']
        save_json(self.path,self.state,expected=previous)


def partitions(start,end):
    hour(start);hour(end)
    if start>=end:raise ValueError('invalid full-stage range')
    while start<end:
        stop=min(start+timedelta(hours=24),end)
        yield start,stop
        start=stop


class PartitionGuard(Stage3Guard):
    def __init__(self, root, aggregate):
        self.aggregate=aggregate
        super().__init__(root)

    def reserve(self,name,amount):
        self.aggregate.reserve(name,amount)
        super().reserve(name,amount)

    def check(self):
        self.aggregate.check_time()
        super().check()


def run(root):
    """Execute fixed daily members; publication is a logical collection, not a copy."""
    from datetime import datetime
    from src.v2.forecasting.pipeline import execute_partition
    root=Path(root).resolve();aggregate=AggregateBudget(root)
    document=json.loads((root/'approved_contract.json').read_text())
    contract=document['contract']
    if contract_hash(contract)!=aggregate.auth['contract_hash']:
        raise ValueError('full-stage contract differs')
    revision=json.loads((root/'executed_revision.json').read_text())
    if revision['code_hashes']!=code_hashes():raise ValueError('controller/core revision changed')
    intervals=list(partitions(datetime.fromisoformat(contract['schedule']['start']),datetime.fromisoformat(contract['schedule']['end'])))
    if len(intervals)!=contract['partition']['count']:raise ValueError('partition membership differs')
    lease_dir=root/'controller';lease_dir.mkdir(exist_ok=True)
    lease=lease_dir/'writer.lock'
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=contract_hash(contract)),stream)
        stream.flush();os.fsync(stream.fileno())
    try:
        for index,(start,end) in enumerate(intervals):
            aggregate.check_time();name=f'part_{index:04d}'
            if name in aggregate.state['accepted_partitions']:continue
            local=root/name;local.mkdir(exist_ok=True)
            child=deepcopy(contract);child['schedule']=dict(start=start.isoformat(),end=end.isoformat(),step_hours=1)
            child['full_contract_hash']=document['contract_hash']
            limits=deepcopy(aggregate.auth['limits'])
            for key in ('hash_bytes','input_rows','input_bytes','origin_rows','lead_rows','derived_rows'):
                limits[key]-=aggregate.state['counters'].get(key,0)
            limits['max_disk']-=aggregate.state['retained_bytes']+16*1024**2
            if any(limits[k]<=0 for k in ('max_disk','origin_rows','lead_rows','input_rows')):
                raise RuntimeError('remaining global authority cannot admit next partition')
            auth=local/'authorization.json'
            if not auth.exists():
                save_json(auth,dict(stage=3,scope=aggregate.auth['scope'],status='OWNER_APPROVED',
                    created_epoch=aggregate.auth['created_epoch'],approval_reference='linked full-stage grant '+aggregate.state['authorization_sha256'],
                    input_root=str(Path(contract['source']['manifest']['path']).parent.parent),
                    contract_hash=contract_hash(child),limits=limits,execution_code_hashes=revision['code_hashes']))
            guard=PartitionGuard(local,aggregate)
            # Only prior input authentication proofs are shared; no output or acceptance state is borrowed.
            previous=deepcopy(guard.budget)
            guard.budget['authentication_cache'].update(aggregate.state.get('source_proofs',{}))
            save_json(guard.budget_path,guard.budget,expected=previous)
            ref=execute_partition(guard,'accepted',child)
            from src.v2.forecasting.artifacts import read_result
            for output in ('features.parquet','leads.parquet'):
                observed=sum(b.num_rows for b in read_result(local,ref,guard,output))
                expected=int((end-start).total_seconds()//3600)*len(contract['stations'])*2*(24 if output=='leads.parquet' else 1)
                if observed!=expected:raise ValueError('accepted member population differs')
            old=deepcopy(aggregate.state)
            aggregate.state['accepted_partitions'][name]=dict(output=ref,start=start.isoformat(),end=end.isoformat())
            aggregate.state['retained_bytes']+=sum(p.stat().st_size for p in local.rglob('*') if p.is_file())
            source_root=Path(guard.auth['input_root'])
            aggregate.state['source_proofs']={k:v for k,v in guard.budget['authentication_cache'].items() if Path(k).is_relative_to(source_root)}
            save_json(aggregate.path,aggregate.state,expected=old)
            save_json(root/'progress.json',dict(status='RUNNING',accepted=len(aggregate.state['accepted_partitions']),total=len(intervals),counters=aggregate.state['counters'],elapsed_seconds=time.time()-aggregate.auth['created_epoch']))
            print(f'Accepted {index+1}/{len(intervals)}: {start.isoformat()}',flush=True)
        save_json(root/'collection_candidate.json',dict(status='COMPLETE_MEMBERS_PENDING_GLOBAL_GATE_AND_HUMAN_REVIEW',
            contract_hash=document['contract_hash'],members=aggregate.state['accepted_partitions'],counters=aggregate.state['counters']))
    finally:
        if lease.exists():lease.rename(lease_dir/f'owner_{time.time_ns()}.json')
