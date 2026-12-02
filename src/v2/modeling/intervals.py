"""Bounded calibration groups and frozen test interval application."""

import json

import duckdb
import numpy as np
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.forecasting.folds import literal
from src.v2.modeling.calibration import calibrate_supported_group
from src.v2.modeling.controller import authenticate_holdout_decisions


def calibrate_partitions(guard, refs, block, decisions, policy):
    frozen=authenticate_holdout_decisions(guard,'calibration',decisions)
    if block.role!='calibration' or not refs or len({r['path'] for r in refs})!=len(refs):
        raise ValueError('distinct calibration partitions required')
    scope=contract_hash(dict(refs=refs,window=[block.start.isoformat(),block.end.isoformat()],decisions=frozen,policy=policy))
    paths=[];rows=0
    for ref in refs:
        path=guard.authenticate(ref,guard.path);paths.append(str(path))
        with pq.ParquetFile(path) as parquet: rows+=parquet.metadata.num_rows
    work=guard.path/'calibration';work.mkdir(exist_ok=True)
    summary=work/'summary.json'
    if summary.exists():
        result=json.loads(summary.read_text())
        if result['scope']!=scope: raise ValueError('calibration scope differs')
        for key,pin in result['group_receipts'].items():
            saved=json.loads(guard.authenticate(pin,guard.path).read_text())
            if saved['scope']!=scope or saved['result']!=result['groups'][key]: raise ValueError('calibration group proof differs')
        return result
    groups={};pins={}
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'");db.execute('SET threads=2')
        db.execute(f"SET memory_limit='{guard.limits['duckdb_memory_bytes']}B'")
        db.execute(f"SET max_temp_directory_size='{guard.limits['duckdb_spill_bytes']}B'")
        db.execute('SET temp_directory='+literal(str(guard.path/'calibration_spill')))
        files='['+','.join(literal(p) for p in paths)+']'
        db.execute('CREATE TEMP VIEW residual_inputs AS SELECT * FROM read_parquet('+files+')')
        guard.reserve('derived_rows',rows)
        if db.execute('SELECT count(*) FROM residual_inputs WHERE origin_utc<? OR origin_utc>=?',[block.start,block.end]).fetchone()[0]:
            raise ValueError('calibration input includes another chronological role')
        for direction in ('arrivals','departures'):
            for lead in range(1,25):
                key=f'{direction}_{lead}';checkpoint=work/(key+'.json')
                if checkpoint.exists():
                    saved=json.loads(checkpoint.read_text())
                    if saved['scope']!=scope: raise ValueError('calibration checkpoint differs')
                    result=saved['result']
                else:
                    # Each predicate scan is charged conservatively, even if native pruning helps.
                    guard.reserve('derived_rows',rows)
                    data=db.execute('''SELECT source_station_id,direction,lead,origin_utc,label,point
                      FROM residual_inputs WHERE direction=? AND lead=?''',[direction,lead]).fetchdf()
                    result=calibrate_supported_group(data,policy)
                    save_json(checkpoint,dict(scope=scope,result=result))
                groups[key]=result;pins[key]=guard.pin(checkpoint)
    result=dict(scope=scope,status='AVAILABLE' if all(g['status']=='AVAILABLE' for g in groups.values()) else 'INSUFFICIENT_CALIBRATION',
        groups=groups,group_receipts=pins,inputs=refs,policy=policy,decisions=frozen,
        window=[block.start.isoformat(),block.end.isoformat()],nominal=0.8,
        dependence_caveat='Serial and cross-station dependence; nominal intervals do not imply distribution-free coverage.')
    save_json(summary,result)
    return result


def apply_intervals(rows, calibration):
    if calibration['status']!='AVAILABLE' or len(calibration['groups'])!=48:
        raise ValueError('INSUFFICIENT_CALIBRATION')
    out=rows.copy();out['lower']=np.nan;out['upper']=np.nan;out['calibration_n']=0
    for (direction,lead),positions in out.groupby(['direction','lead']).groups.items():
        group=calibration['groups'][f'{direction}_{lead}'];radius=group['radius']
        if group['status']!='AVAILABLE' or not np.isfinite(radius) or radius<0:
            raise ValueError('invalid frozen calibration group')
        point=out.loc[positions,'point']
        out.loc[positions,'lower']=(point-radius).clip(lower=0)
        out.loc[positions,'upper']=point+radius
        out.loc[positions,'calibration_n']=group['n']
    out['nominal_coverage']=0.8
    return out
