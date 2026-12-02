"""Accept completed Stage 4 research artifacts without rebuilding predictions."""

from datetime import timedelta
from copy import deepcopy
import json
import math
import os
from pathlib import Path
import time

import duckdb
import pandas as pd
import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.modeling.acceptance import GROUP_KEYS,SUMS,metric_sums,finalize_sums,verify_test_projection
from src.v2.modeling.artifacts import publish_bundle,read_bundle
from src.v2.modeling.controller import authenticate_holdout_decisions
from src.v2.modeling.models import KEYS


def _json(guard,pin):
    return json.loads(guard.authenticate(pin,guard.path).read_text())


def _freeze_report(path,value,*,text=False):
    if path.exists():
        saved=path.read_text() if text else json.loads(path.read_text())
        if saved!=value:raise ValueError('immutable acceptance report differs')
    elif text:path.write_text(value)
    else:save_json(path,value)


def _training_audit(guard,final_directions):
    specs=[(f['name']+'_'+d,pd.Timestamp(f['fit_cutoff']),d)
        for f in guard.auth['evaluation']['folds'] for d in ('arrivals','departures')]
    cutoff=pd.Timestamp(next(b['start'] for b in guard.auth['evaluation']['blocks'] if b['role']=='calibration'))
    specs += [('final_'+d,cutoff,d) for d in final_directions]
    results=[]
    with duckdb.connect(str(guard.path/'samples.duckdb'),read_only=True) as db:
        members=[r[0] for r in db.execute('SELECT member FROM completed_members ORDER BY member').fetchall()]
        if members!=sorted(guard.auth['members']):raise ValueError('development member coverage differs')
        for table,cutoff,direction in specs:
            receipt_pin=guard.pin(guard.path/'models'/(table+'.json'))
            receipt=_json(guard,receipt_pin)
            guard.authenticate(receipt['model'],guard.path)
            guard.reserve('derived_rows',receipt['training_rows'])
            row=db.execute(f'''SELECT count(*),count(*) FILTER (WHERE target_end>? OR origin_utc>=?
                OR max_feature_bucket_end>origin_utc OR feature_eligible IS DISTINCT FROM TRUE
                OR label IS NULL OR label<0 OR direction<>?),
                count(DISTINCT (source_station_id,direction,origin_utc,lead)) FROM {table}''',[cutoff,cutoff,direction]).fetchone()
            if row!=(receipt['training_rows'],0,receipt['training_rows']) or pd.Timestamp(receipt['fit_cutoff'])!=cutoff:
                raise ValueError('training maturity or receipt differs')
            results.append(dict(table=table,rows=row[0],violations=row[1],fit_cutoff=cutoff.isoformat(),
                model_receipt=receipt_pin,selected_key_hash=receipt['selected_key_hash']))
    return dict(status='PASS',development_members=len(members),fits=results)


def _validation_audit(guard,selection):
    summaries=[]
    for pin in selection['checkpoints']:
        checkpoint=_json(guard,pin);guard.authenticate(checkpoint['predictions'],guard.path)
        summaries.extend(checkpoint['metrics'])
    scores=[];winners={};priority=guard.auth['policy']['tie_priority']
    for direction in ('arrivals','departures'):
        options=[];populations=set()
        for predictor in priority:
            group=[r for r in summaries if r['direction']==direction and r['predictor']==predictor]
            n=sum(r['n'] for r in group);actual=math.fsum(r['sum_actual'] for r in group)
            populations.add((n,actual));mae=math.fsum(r['absolute_error_sum'] for r in group)/n if n else None
            scores.append(dict(direction=direction,predictor=predictor,n=n,sum_actual=actual,mae=mae))
            if mae is not None:options.append((mae,priority.index(predictor),predictor))
        if len(populations)!=1 or not options:raise ValueError('validation common population differs')
        winners[direction]=min(options)[2]
    if scores!=selection['scores'] or winners!=selection['winners']:
        raise ValueError('frozen validation selection does not reconcile')
    return dict(status='PASS_AUTHENTICATED_CHECKPOINT_RECONCILIATION',scores=scores,winners=winners,
        limitation='Checkpoint metrics are authenticated production summaries; independent reference tests validate metric calculations.')


def accept_completed(guard):
    """Run only after the holdout worker releases its lock; charge all new work."""
    root=guard.path;work=root/'research_acceptance_v1'
    if (root/'full_stage.lock').exists():raise ValueError('holdout worker or unresolved lock remains')
    if guard.budget.get('scientific_acceptance'):
        receipt=_json(guard,guard.budget['scientific_acceptance'])
        reader=read_accepted_trajectories(guard,receipt['accepted']);next(reader);reader.close()
        return receipt
    work.mkdir(exist_ok=True);lease=work/'writer.lock'
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time()),stream);stream.flush();os.fsync(stream.fileno())
    started=time.monotonic()
    try:
        candidate=_json(guard,guard.pin(root/'full_candidate_receipt.json'))
        if candidate['status']!='COMPLETE_CANDIDATE_PENDING_ACCEPTANCE':raise ValueError('completed candidate required')
        bundle=read_bundle(guard,candidate['candidate']);decisions=candidate['decisions']
        authenticate_holdout_decisions(guard,'test',decisions)
        selection=_json(guard,bundle['outputs']['validation_selection.json'])
        predictor=_json(guard,decisions['predictor'])['payload']
        if predictor['winners']!=selection['winners']:raise ValueError('frozen winners differ')
        training=_training_audit(guard,predictor['models']);validation=_validation_audit(guard,selection)
        calibration=_json(guard,bundle['outputs']['calibration.json'])
        if calibration['status']!='AVAILABLE' or len(calibration['groups'])!=48:raise ValueError('INSUFFICIENT_CALIBRATION')
        declared_calibration=next(b for b in guard.auth['evaluation']['blocks'] if b['role']=='calibration')
        if calibration['window']!=[declared_calibration['start'],declared_calibration['end']]:
            raise ValueError('calibration window differs')
        if _json(guard,decisions['calibration'])['payload']['calibration']!=bundle['outputs']['calibration.json']:
            raise ValueError('calibration differs from frozen test intent')
        expected_calibration_days=int((pd.Timestamp(declared_calibration['end'])-pd.Timestamp(declared_calibration['start'])).total_seconds()/86400)
        if len(calibration['inputs'])!=expected_calibration_days:raise ValueError('calibration partition coverage differs')
        for key,pin in calibration['group_receipts'].items():
            saved=_json(guard,pin)
            if saved['scope']!=calibration['scope'] or saved['result']!=calibration['groups'][key]:
                raise ValueError('calibration group differs')
            group=saved['result'];policy=guard.auth['policy']['calibration_support']
            if (group['rank']!=(4*(group['n']+1)+4)//5 or group['rank']>group['n']
                    or group['failed_support'] or group['policy']!=policy
                    or any(group['support'][k]<policy['min_'+k] for k in ('pairs','origins','days','ids'))):
                raise ValueError('INSUFFICIENT_CALIBRATION')
        source_root=Path(guard.auth['stage2_manifest']['path']).parent.parent
        source=json.loads(guard.authenticate(guard.auth['stage2_manifest'],source_root).read_text())
        cohort=json.loads(guard.authenticate(source['outputs']['training_cohort.json'],source_root).read_text())
        if cohort['cohort_hash']!=guard.auth['cohort'] or set(cohort['source_station_ids'])!=set(guard.auth['stations']):
            raise ValueError('frozen cohort differs')
        volumes={s:sum(float(v[1]) for v in cohort['training_summary'][s]) for s in guard.auth['stations']}
        low,high=pd.Series(volumes).quantile([1/3,2/3]).tolist()
        bands={s:'LOW' if n<=low else 'MID' if n<=high else 'HIGH' for s,n in volumes.items()}
        block=next(b for b in guard.auth['evaluation']['blocks'] if b['role']=='test')
        cursor=pd.Timestamp(block['start']);test_end=pd.Timestamp(block['end'])
        fit_cutoff=pd.Timestamp(next(b['start'] for b in guard.auth['evaluation']['blocks'] if b['role']=='calibration'))
        partials=[];proofs=[];pins={};scope=contract_hash(dict(candidate=candidate['candidate'],volume=bands))
        while cursor<test_end:
            end=min(cursor+timedelta(days=1),test_end);name=cursor.strftime('%Y%m%dT%H')
            output=bundle['outputs']['test_'+name+'.parquet']
            source_ref=_json(guard,guard.pin(root/'holdout'/('test_'+name+'.json')))['output']
            scored_ref=_json(guard,guard.pin(root/'test_exports'/(name+'.parquet.json')))['input']
            checkpoint=work/(name+'.json');metrics_path=work/(name+'_sums.parquet')
            refs=dict(source=source_ref,scored=scored_ref,output=output)
            if checkpoint.exists():
                saved=_json(guard,guard.pin(checkpoint))
                if saved['scope']!=scope or saved['inputs']!=refs:raise ValueError('acceptance checkpoint differs')
                guard.authenticate(saved['metrics'],root);proof=saved['proof']
            else:
                if metrics_path.exists():raise ValueError('uncheckpointed acceptance metrics; preserve for explicit recovery')
                frames=[]
                for ref in refs.values():
                    path=guard.authenticate(ref,root)
                    with pq.ParquetFile(path) as parquet:guard.reserve('derived_rows',parquet.metadata.num_rows)
                    frames.append(pd.read_parquet(path))
                proof=verify_test_projection(*frames,cursor,end,test_end,guard.auth['stations'],calibration,
                    fit_cutoff,selection['winners'])
                guard.reserve('derived_rows',len(frames[-1])*25)
                sums=metric_sums(frames[-1],bands)
                reserve_phase(guard,output_bytes=int(sums.memory_usage(deep=True).sum())*2)
                sums.to_parquet(metrics_path,index=False)
                saved=dict(scope=scope,inputs=refs,proof=proof,metrics=guard.pin(metrics_path));save_json(checkpoint,saved)
                del frames,sums
            proofs.append(dict(**proof,inputs=refs,metric_sums=saved['metrics']))
            partials.append(saved['metrics']);pins['test_'+name+'.parquet']=output['path'];cursor=end
        pooled=None
        for pin in partials:
            path=guard.authenticate(pin,root)
            with pq.ParquetFile(path) as parquet:guard.reserve('derived_rows',parquet.metadata.num_rows)
            table=pd.read_parquet(path)
            # Collapse each day immediately; retaining all daily summaries recreates a history-sized join.
            pooled=table if pooled is None else pd.concat([pooled,table],ignore_index=True)
            pooled=pooled.groupby(GROUP_KEYS,sort=True)[SUMS].sum().reset_index()
        metrics=finalize_sums(pooled)
        from src.v2.modeling.pilot import revision
        intent_path=work/'report_intent.json';report_revision=revision()
        if intent_path.exists():
            intent=json.loads(intent_path.read_text())
            if intent['scope']!=scope or intent['revision']!=report_revision:
                raise ValueError('acceptance report intent differs')
        else:
            intent=dict(scope=scope,revision=report_revision,counter_snapshot=deepcopy(guard.budget['counters']))
            save_json(intent_path,intent)
        # JSON null, not NaN, represents unsupported denominators in public metrics.
        _freeze_report(work/'metrics.json',metrics.to_json(orient='records',indent=2),text=True)
        _freeze_report(work/'baseline_comparison.json',metrics.loc[metrics.dimension.eq('all')].to_json(orient='records',indent=2),text=True)
        trajectory=dict(status='PASS_EXACT_PROJECTIONS',partitions=proofs,
            scheduled=sum(p['scheduled'] for p in proofs),zero_time_leakage_violations=True)
        _freeze_report(work/'full_trajectory_validation.json',trajectory)
        _freeze_report(work/'test_split_audit.json',dict(training=training,validation=validation,blocks=guard.auth['evaluation']['blocks'],
            test_decision=decisions['test_intent'],volume_policy=dict(basis='FROZEN_TRAINING_LOCAL_ACTIVITY',low_max=low,mid_max=high),
            v1_comparison='Separate historical V1 metrics; not a matched evaluation.',
            calibration_dependence=calibration['dependence_caveat']))
        _freeze_report(work/'run_manifest.json',dict(target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',
            producer_authorization_sha256=guard.budget['authorization_sha256'],policy=guard.auth['policy'],
            collection=guard.auth['collection'],stage2=guard.auth['stage2_manifest'],cohort=guard.auth['cohort'],
            evaluation=guard.auth['evaluation'],decisions=decisions,acceptance_revision=intent['revision'],
            executed_holdout_revision=guard.pin(guard.execution_root/'execution_frozen.json')
                if guard.auth['scope']!='SYNTHETIC_FIXTURE_ONLY' else 'SYNTHETIC_FIXTURE_ONLY',
            interval_nominal=.8,aggregation_calendar='UTC month and meteorological season',
            counters_at_report_freeze=intent['counter_snapshot']))
        for name in ('metrics.json','baseline_comparison.json','run_manifest.json',
                     'full_trajectory_validation.json','test_split_audit.json'):pins[name]=work/name
        pins.update({name:ref['path'] for name,ref in bundle['outputs'].items() if not name.startswith('test_')})
        collection=json.loads(guard.authenticate(guard.auth['collection'],Path(guard.auth['input_root'])).read_text())
        lineage=dict(status='SCIENTIFIC_CHECKS_PASS_PENDING_READER',target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',candidate=candidate['candidate'],
            collection=guard.auth['collection'],stage2=guard.auth['stage2_manifest'],cohort=guard.auth['cohort'],
            feature_contract_hash=collection['contract_hash'],decisions=decisions,models=predictor['models'],
            model_hashes={d:predictor['models'][d]['sha256'] if winner=='point' else contract_hash(
                dict(baseline=winner,feature_contract_hash=collection['contract_hash'])) for d,winner in selection['winners'].items()},
            row_lineage='Normal accepted reader attaches pinned model/data/feature hashes to every row; immutable projections are not copied.',
            scope_caveat='Retrospective snapshot-recorded ID activity; not physical station identity, calendar-total demand or observed inventory.')
        accepted=publish_bundle(guard,'accepted_research_v1',pins,lineage)
        before=dict(guard.budget['counters'])
        reader=_iter_trajectories(guard,read_bundle(guard,accepted),16384,root)
        first=next(reader);assert first.model_hash.notna().all() and first.data_hash.eq(guard.auth['stage2_manifest']['sha256']).all()
        reader.close()
        if any(guard.budget['counters'].get(k,0)!=before.get(k,0) for k in ('input_rows','input_bytes','model_fits','prediction_rows')):
            raise ValueError('accepted reader unexpectedly reprocessed sources or models')
        receipt=dict(status='PASS_RESEARCH_SCOPE',accepted=accepted,trajectory_rows=trajectory['scheduled'],
            test_partitions=len(proofs),elapsed_seconds=time.monotonic()-started,counters=deepcopy(guard.budget['counters']),
            cache_source_reparse_rows=0,resources=guard.measurements())
        receipt_path=work/f'scientific_acceptance_{time.time_ns()}.json'
        save_json(receipt_path,receipt)
        pin=guard.pin(receipt_path);previous=deepcopy(guard.budget)
        guard.budget['scientific_acceptance']=pin;save_json(guard.budget_path,guard.budget,expected=previous)
        try:
            reader=read_accepted_trajectories(guard,accepted);next(reader);reader.close()
        except BaseException:
            previous=deepcopy(guard.budget);guard.budget.pop('scientific_acceptance',None)
            save_json(guard.budget_path,guard.budget,expected=previous)
            raise
        return receipt
    finally:
        lease.rename(work/f'owner_{time.time_ns()}.json')


def read_accepted_trajectories(guard,ref,batch_size=16384,*,producer_root=None,members=None,columns=None):
    """Expose row lineage from the authenticated logical bundle, without data copies."""
    root=Path(producer_root).resolve() if producer_root is not None else guard.path
    planning_columns={'source_station_id','direction','origin_utc','lead','target_start','target_end','point','status',
        'fit_cutoff_utc','lower','upper','calibration_n','nominal_coverage','feature_eligible','max_feature_bucket_end'}
    if members is not None and (columns is None or any(not n.startswith('test_') or not n.endswith('.parquet') for n in members)):
        raise ValueError('selected forecasts require explicit planning columns and test members')
    if columns is not None and (not isinstance(columns,(list,tuple)) or len(set(columns))!=len(columns)
            or not set(columns)<=planning_columns or not {'source_station_id','direction','origin_utc'}<=set(columns)):
        raise ValueError('unsupported planning projection; evaluation labels are forbidden')
    bundle=read_bundle(guard,ref,producer_root=root,members=members)
    producer=guard.budget if root==guard.path else json.loads((root/'budget.json').read_text())
    pin=producer.get('scientific_acceptance')
    if not pin:raise ValueError('scientific acceptance required')
    receipt=json.loads(guard.authenticate(pin,root).read_text())
    if receipt['status']!='PASS_RESEARCH_SCOPE' or receipt['accepted']!=ref:
        raise ValueError('scientific acceptance differs')
    yield from _iter_trajectories(guard,bundle,batch_size,root,members=members,columns=columns)


def _iter_trajectories(guard,bundle,batch_size,root,*,members=None,columns=None):
    lineage=bundle['lineage']
    if lineage.get('status')!='SCIENTIFIC_CHECKS_PASS_PENDING_READER':raise ValueError('scientific checks required')
    if type(batch_size) is not int or not 0<batch_size<=65536:raise ValueError('bounded reader batch required')
    for name,pin in sorted(bundle['outputs'].items()):
        if not (name.startswith('test_') and name.endswith('.parquet')):continue
        if members is not None and name not in members:continue
        path=guard.authenticate(pin,root)
        if members is not None:guard.reserve('forecast_bytes',pin['bytes'])
        with pq.ParquetFile(path) as parquet:
            physical=columns;renames={}
            if columns is not None:
                schema=set(parquet.schema_arrow.names);aliases={'status':'prediction_status'}
                physical=[]
                for field in columns:
                    source=field if field in schema else aliases.get(field,field)
                    if source not in schema:raise ValueError('planning schema missing required field: '+field)
                    physical.append(source)
                    if source!=field:renames[source]=field
            if members is not None:guard.reserve('forecast_rows',parquet.metadata.num_rows)
            for batch in parquet.iter_batches(batch_size=batch_size,columns=physical):
                guard.reserve('derived_rows',batch.num_rows);rows=batch.to_pandas()
                if renames:rows=rows.rename(columns=renames)
                rows['forecast_origin_utc']=rows.origin_utc
                rows['model_hash']=rows.direction.map(lineage.get('model_hashes',{d:p['sha256'] for d,p in lineage['models'].items()}))
                rows['data_hash']=lineage['stage2']['sha256'];rows['collection_hash']=lineage['collection']['sha256']
                rows['cohort_hash']=lineage['cohort'];rows['feature_contract_hash']=lineage['feature_contract_hash']
                yield rows
