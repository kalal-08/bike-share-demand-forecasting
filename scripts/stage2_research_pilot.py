"""One owner-bounded retained-Parquet research pilot; no acquisition or expansion."""

import json
import hashlib
import os
from pathlib import Path
import sys
import time
from datetime import datetime, timezone, timedelta

import psutil

from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.data.collections import _safe, _authenticate, _pin, _chain, _source_rows, _classify
from src.v2.data.station_hour import contract_hash
from src.v2.data.research import ResearchHours, source_scope, in_pilot_scope
from src.v2.data.station_hour_artifacts import publish_station_hours, read_station_hours

GIB=1024**3
CODE_FILES=['src/v2/data/collections.py','src/v2/data/research.py',
    'src/v2/data/station_hour_artifacts.py','scripts/stage2_research_pilot.py',
    'src/v2/data/reconcile.py','src/v2/data/station_hour.py','src/v2/data/station_history.py',
    'scripts/stage0_snapshot.py','scripts/stage0_audit.py','src/v2/data/verification.py',
    'src/v2/data/ingest.py','src/v2/contracts/trip.py']


class PilotMeter(ResourceGuard):
    """Charge durable reservations first; successful phase proofs never refund debt."""
    def __init__(self,work):
        self.work=Path(work);self.auth=json.loads((self.work/'authorization.json').read_text())
        self.budget=json.loads((self.work/'budget.json').read_text());self.limits=self.auth['limits']
        if hashlib.sha256((self.work/'authorization.json').read_bytes()).hexdigest()!=self.budget['authorization_sha256']:
            raise ValueError('authorization anchor changed')
        remaining=self.limits['runtime_seconds']-(time.time()-self.auth['start_epoch'])
        if remaining<=0:raise RuntimeError('original grant runtime exhausted')
        super().__init__(self.work,max_seconds=remaining,max_rss=self.limits['max_rss_bytes'],
            max_disk=self.limits['max_disk_bytes'],min_free=self.limits['min_free_bytes'],
            min_available_ram=self.limits['min_available_ram_during'])
        self.io_start=self.process.io_counters();self.last_progress=time.monotonic()
        self.phase_started=time.monotonic();self.timings={}

    def persist(self):
        self.budget['grant_elapsed_seconds']=time.time()-self.auth['start_epoch']
        save_json(self.work/'budget.json',self.budget)

    def reserve(self,name,count):
        if type(count) is not int or count<0 or self.budget[name]+count>self.limits[name]:
            raise RuntimeError(name+' ceiling')
        self.budget[name]+=count;self.persist()

    def phase(self,name):
        now=time.monotonic();previous=self.budget['phase']
        self.timings[previous]=self.timings.get(previous,0)+now-self.phase_started
        self.phase_started=now;self.budget['phase']=name;self.persist()

    def check(self):
        super().check()
        if time.monotonic()-self.last_progress>=15:
            io=self.process.io_counters()
            print(json.dumps(dict(phase=self.budget['phase'],source_decoded=self.budget['source_decoded_rows'],
                scoped=self.budget['scoped_occurrences'],identity_selects=self.budget['identity_selects'],
                process_read_transfer_bytes=io.read_bytes-self.io_start.read_bytes)),flush=True)
            self.last_progress=time.monotonic()

    def reserve_source(self,count):
        required=self.budget['source_decoded_rows']+count
        if required>self.budget['source_reserved_rows']:
            growth=min(max(65536,required-self.budget['source_reserved_rows']),
                self.limits['source_reserved_rows']-self.budget['source_reserved_rows'])
            self.reserve('source_reserved_rows',growth)
        if required>self.budget['source_reserved_rows']:raise RuntimeError('source row ceiling')

    def note_source_decoded(self,count):self.budget['source_decoded_rows']+=count

    def reserve_identity_query(self,count):
        if (self.budget['identity_selects']+1>self.limits['identity_selects']
                or self.budget['identity_probes']+count>self.limits['identity_probes']):
            raise RuntimeError('identity query/probe ceiling')
        self.budget['identity_selects']+=1;self.budget['identity_probes']+=count;self.persist()

    def note_identity_row(self):self.budget['identity_rows_returned']+=1

    def pin(self,path):
        size=Path(path).stat().st_size;self.reserve('hash_reserved_bytes',size)
        result=_pin(Path(path),self.check);self.budget['hash_completed_bytes']+=size;self.persist()
        return result

    def authenticate(self,pin,root):
        size=pin.get('bytes',Path(pin['path']).stat().st_size);self.reserve('hash_reserved_bytes',size)
        result=_authenticate(pin,root,self.check);self.budget['hash_completed_bytes']+=size;self.persist()
        return result

    def measurements(self):
        result=super().measurements()
        io=self.process.io_counters()
        result.update(process_read_transfer_bytes=io.read_bytes-self.io_start.read_bytes,
            process_read_calls=io.read_count-self.io_start.read_count,
            io_limitations='OS process read-transfer counters, not device traffic or SQLite page-cache misses; worker launches no children',
            grant_elapsed_seconds=time.time()-self.auth['start_epoch'],phase_seconds=self.timings)
        return result


def metadata_plan(root,ref):
    """Read only bounded JSON before reserving the expensive complete-chain hash."""
    expected=[];pins=[];private=root/'data/v2/stage1';seen=set()
    while ref:
        path=_safe(ref['path'],private)
        if path in seen or len(seen)>=24 or path.suffix!='.json' or path.stat().st_size>8*1024**2:
            raise ValueError('unsafe metadata chain')
        seen.add(path);value=json.loads(path.read_text());expected.append(value);pins.append(ref)
        pins.extend([value['identity'],value['source_proof'],*value['objects']])
        if value.get('logical_reader'):pins.append(value['logical_reader'])
        ref=value['parent']
    return expected,sum(pin.get('bytes',Path(pin['path']).stat().st_size) for pin in pins),pins


def input_metadata(pins):
    result={}
    for pin in pins:
        path=Path(pin['path']);stat=path.stat()
        result[str(path)]=[stat.st_size,stat.st_mtime_ns,stat.st_ino]
    return result


def load_scan_checkpoint(work,meter):
    """Authenticate completed output, then reuse the prior input-byte proof explicitly."""
    anchor=meter.budget.get('completed_scan_anchor')
    if not anchor:raise ValueError('no durable complete-scan anchor; no source restart authorized')
    descriptor=json.loads(meter.authenticate(anchor,work).read_text())
    required={'result.json','quality_ledger.jsonl','scope.json','authenticated_chain.json',
        'executed_code.json','eof_2026-04.json','eof_2026-05.json'}
    if set(descriptor['outputs'])!=required:raise ValueError('incomplete source-scan descriptor')
    if any(Path(pin['path']).resolve()!=work/name for name,pin in descriptor['outputs'].items()):
        raise ValueError('source-scan descriptor path differs')
    for pin in descriptor['outputs'].values():meter.authenticate(pin,work)
    chain=json.loads((work/'authenticated_chain.json').read_text())
    if input_metadata([dict(path=path) for path in chain['input_metadata']])!=chain['input_metadata']:
        raise ValueError('input identity/metadata changed; proof reuse forbidden')
    # Metadata continuity reuses the original hash proof; it is not a fresh byte check.
    result=json.loads((work/'result.json').read_text())
    for row in result['rows']:
        for field in ('bucket_start_utc','bucket_end_utc'):row[field]=datetime.fromisoformat(row[field])
    return result


def reconcile_ledger(work,result,meter):
    from collections import Counter
    counts=Counter();denominators=Counter();previous=None
    with (work/'quality_ledger.jsonl').open(encoding='utf8') as stream:
        for line in stream:
            event=json.loads(line);order=(event['record_index'],('departures','arrivals').index(event['direction']))
            if previous is not None and order<=previous:raise ValueError('ledger provenance order differs')
            previous=order;denominators[event['direction']]+=1
            if event['research_outcome']=='COUNTED':
                if event['row_outcome'] in {'EXACT_DUPLICATE','CONFLICTING_RIDE_ID','MISSING_RIDE_ID'} or 'INVALID_DURATION' in event['reason_codes']:
                    raise ValueError('excluded occurrence entered count')
                instant=datetime.fromisoformat(event['instant_utc']).replace(minute=0,second=0,microsecond=0)
                counts[event['raw_station_id'],event['direction'],instant]+=1
    if dict(denominators)!=result['denominators']:raise ValueError('independent ledger denominator differs')
    for row in result['rows']:
        if counts[row['source_station_id'],row['direction'],row['bucket_start_utc']]!=row['diagnostic_known_count']:
            raise ValueError('independent directional projection differs')
    meter.check()


def finalize(work,meter,result):
    meter.phase('scoped_reconciliation');reconcile_ledger(work,result,meter)
    positive=any((row['snapshot_recorded_endpoint_count'] or 0)>0 for row in result['rows'])
    paired=any(all(next(row for row in result['rows'] if row['bucket_start_utc']==bucket and row['direction']==d)['research_eligible']
        for d in ('departures','arrivals')) for bucket in {row['bucket_start_utc'] for row in result['rows']})
    if not positive or not paired:raise RuntimeError('no positive paired-hour research proof; no gate relaxation')
    meter.phase('publication')
    lineage=json.loads((work/'executed_code.json').read_text())
    metadata=dict(pilot_selection_hash=contract_hash(['PREDECLARED_5276.04',result['scope']['windows']]),
        cohort_status='PILOT_PREDECLARED_NOT_FROZEN_COHORT',quality_ledger=meter.pin(work/'quality_ledger.jsonl'),
        timestamp_policy='NY_WALL_PROVISIONAL_V1',data_scope='AUTHENTIC_PILOT',
        source_scope=result['scope'],authorization=meter.budget['authorization_sha256'],executed_code=lineage,
        pilot_gate=dict(path=str(work/'budget.json'),authorization_sha256=meter.budget['authorization_sha256']))
    output=publish_station_hours(work,'accepted_research_v1',result,metadata,meter)
    meter.phase('cache_verification');before=meter.budget['source_reserved_rows']
    if publish_station_hours(work,'accepted_research_v1',result,metadata,meter)!=output:raise ValueError('cache changed')
    table=read_station_hours(work,output,meter,_candidate=True)
    if meter.budget['source_reserved_rows']!=before or table.num_rows!=len(result['rows']):raise ValueError('cache reparsed source')
    meter.phase('closeout')
    save_json(work/'pilot_validation.json',dict(status='PASS_RESEARCH_PILOT_CHECKS',output=output,
        budget=meter.budget,measurements=meter.measurements(),positive_endpoint=positive,paired_hour=paired,
        full_stage2_pass=False,original_target_verified=False,training_cohort_frozen=False,
        zero_source_reparse_cache=True,result=result_to_json(result)))
    verification=meter.pin(work/'pilot_validation.json');meter.check()
    meter.budget.update(status='PASS_RESEARCH_PILOT_ONLY',accepted_manifest_sha256=output['sha256'],
        verification_receipt=verification)
    # This single durable marker is the public acceptance boundary.
    meter.persist();meter.stop()
    print('PASS_RESEARCH_PILOT_ONLY',flush=True)


def main(work):
    root=Path.cwd();work=Path(work).resolve()
    lock=work/'pilot.lock'
    with lock.open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),started=time.time()),stream)
        stream.flush();os.fsync(stream.fileno())
    meter=PilotMeter(work)
    if meter.budget['status']!='READY_FOR_AUTHENTIC_PILOT':raise ValueError('preconditions not passed or attempt already started')
    preconditions=json.loads(meter.authenticate(meter.budget['preconditions_pin'],work).read_text())
    if preconditions['status']!='PASS':raise ValueError('synthetic/contract preconditions not satisfied')
    for name,expected_hash in {**preconditions['code_hashes'],**preconditions['contract_hashes']}.items():
        if meter.pin(root/name)['sha256']!=expected_hash:raise ValueError('tested code/contract changed: '+name)
    if psutil.virtual_memory().available<meter.limits['min_available_ram_before']:raise RuntimeError('prelaunch RAM reserve')
    meter.budget['pilot_owner']=meter.pin(lock);meter.persist()
    meter.budget['status']='RUNNING_ONE_ATTEMPT';meter.persist();meter.start()
    try:
        meter.phase('preflight')
        ref=dict(path=str(root/'data/v2/stage1/batch3_202609_recovery1/accepted/manifest.json'),
            sha256=meter.auth['root_manifest_sha256'])
        declared,hash_bytes,input_pins=metadata_plan(root,ref)
        selected=[m for m in reversed(declared) if m['source_month'] in {'2026-04','2026-05'}]
        if [m['source_month'] for m in selected]!=['2026-04','2026-05']:raise ValueError('selected months differ')
        for item in selected:
            plan=json.loads(Path(item['logical_reader']['path']).read_text())
            if plan['mode']!='ROW_GROUP_RANGES':raise ValueError('physical read plan would require unsupported rereads')
        code=work/'executed_source';code.mkdir()
        lineage={}
        for name in CODE_FILES:
            target=code/Path(name).name;target.write_bytes((root/name).read_bytes());lineage[name]=meter.pin(target)
        save_json(work/'executed_code.json',lineage)
        meter.phase('input_authentication');meter.reserve('hash_reserved_bytes',hash_bytes)
        manifests=_chain(ref,meter.check)
        meter.budget['hash_completed_bytes']+=hash_bytes;meter.persist()
        if manifests!=declared:raise ValueError('metadata plan changed during authentication')
        save_json(work/'authenticated_chain.json',dict(root=ref,hash_bytes=hash_bytes,
            selected_months=['2026-04','2026-05'],input_metadata=input_metadata(input_pins)))
        t=datetime(2026,4,15,4,tzinfo=timezone.utc);boundary=datetime(2026,5,1,3,tzinfo=timezone.utc)
        windows=[(t,t+timedelta(hours=2)),(boundary,boundary+timedelta(hours=2))]
        scope=source_scope(ref['sha256'],[dict(source_month=m['source_month'],objects=[
            dict(bytes=p['bytes'],sha256=p['sha256']) for p in m['objects']]) for m in selected],windows)
        save_json(work/'scope.json',json.loads(json.dumps(scope,default=lambda value:value.isoformat())))
        ledger_path=work/'quality_ledger.jsonl';meter.phase('selected_source_scan')
        with ledger_path.open('x',encoding='utf8') as ledger:
            def sink(event):
                encoded=json.dumps(event,sort_keys=True,default=lambda value:value.isoformat())+'\n'
                if ledger.tell()+len(encoded.encode())>GIB:raise RuntimeError('bounded ledger allocation')
                ledger.write(encoded)
            aggregator=ResearchHours(scope,{'5276.04'},windows,sink,max_cells=meter.limits['output_cells'])
            processed=0
            for manifest in selected:
                batch=[];month_processed=0
                for row in _source_rows(manifest['objects'],meter.check,manifest['logical_reader'],meter=meter):
                    processed+=1;month_processed+=1
                    if in_pilot_scope(row,{'5276.04'},windows):
                        if meter.budget['scoped_occurrences']>=meter.limits['scoped_occurrences']:raise RuntimeError('scoped occurrence ceiling')
                        meter.budget['scoped_occurrences']+=1;batch.append(row)
                    if len(batch)==500:
                        meter.persist()
                        for event in _classify(batch,manifests,'quality',meter=meter):
                            meter.budget['endpoint_visits']+=1;aggregator.consume(event)
                        batch=[]
                if batch:
                    meter.persist()
                    for event in _classify(batch,manifests,'quality',meter=meter):
                        meter.budget['endpoint_visits']+=1;aggregator.consume(event)
                ledger.flush();os.fsync(ledger.fileno());meter.persist()
                snapshot=aggregator.finish(False)
                save_json(work/('eof_'+manifest['source_month']+'.json'),dict(processed=month_processed,
                    budget=meter.budget,diagnostic=json.loads(json.dumps(snapshot,default=lambda value:value.isoformat()))))
            if processed!=8555249 or meter.budget['source_decoded_rows']!=8555249:
                raise ValueError('physical source reconciliation differs')
        result=aggregator.finish(True)
        save_json(work/'result.json',json.loads(json.dumps(result,default=lambda value:value.isoformat())))
        proof={name:meter.pin(work/name) for name in ['result.json','quality_ledger.jsonl','scope.json',
            'authenticated_chain.json','executed_code.json','eof_2026-04.json','eof_2026-05.json']}
        save_json(work/'complete_scan_descriptor.json',dict(outputs=proof,source_csv_rows_parsed=0))
        meter.budget['completed_scan_anchor']=meter.pin(work/'complete_scan_descriptor.json');meter.persist()
        meter.phase('scoped_reconciliation')
        if any(value!=meter.budget['scoped_occurrences'] for value in result['denominators'].values()):
            raise ValueError('directional occurrence ledger does not reconcile')
        if meter.budget['endpoint_visits']!=2*meter.budget['scoped_occurrences']:raise ValueError('endpoint reconciliation differs')
        finalize(work,meter,load_scan_checkpoint(work,meter))
    except Exception as error:
        meter.budget['status']='BLOCKED';meter.budget['failures'].append(dict(type=type(error).__name__,reason=str(error),phase=meter.budget['phase']))
        meter.persist();save_json(work/'failure.json',dict(reason=str(error),budget=meter.budget,measurements=meter.measurements()))
        raise
    finally:
        meter.stop()
        # Keep the execution owner record; this grant permits no cleanup.


def result_to_json(value):return json.loads(json.dumps(value,default=lambda item:item.isoformat()))


if __name__=='__main__':main(sys.argv[1])
