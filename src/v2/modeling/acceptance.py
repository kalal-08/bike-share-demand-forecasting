"""Bounded independent trajectory checks and additive held-out metric summaries."""

import numpy as np
import pandas as pd

from src.v2.modeling.models import KEYS
from src.v2.modeling.pilot import BASELINES

GROUP_KEYS=['dimension','group','direction','lead','predictor']
SUMS=['scheduled','n','actual_sum','absolute_error_sum','squared_error_sum','error_sum',
      'interval_n','covered','width_sum']


def verify_test_projection(source, predicted, output, start, end, test_end, stations,
                           calibration, fit_cutoff, winners):
    """Compare every retained field; totals alone cannot authenticate a projection."""
    frames=[f.sort_values(KEYS).reset_index(drop=True) for f in (source,predicted,output)]
    source,predicted,output=frames
    expected=int((end-start).total_seconds()/3600)*len(stations)*2*24
    for frame in frames:
        if (len(frame)!=expected or frame[KEYS].isna().any().any() or frame.duplicated(KEYS).any()
                or set(frame.source_station_id)!=set(stations)
                or set(frame.direction)!={'arrivals','departures'}
                or not frame.origin_utc.ge(start).all() or not frame.origin_utc.lt(end).all()
                or not frame.origin_utc.eq(frame.origin_utc.dt.floor('h')).all()
                or not frame.lead.between(1,24).all()
                or not frame.groupby(KEYS[:-1]).size().eq(24).all()):
            raise ValueError('scheduled trajectory grid differs')
    pd.testing.assert_frame_equal(source,predicted[source.columns],check_exact=True)
    pd.testing.assert_frame_equal(predicted,output[predicted.columns],check_exact=True)
    if (not output.target_start.eq(output.origin_utc+pd.to_timedelta(output.lead-1,unit='h')).all()
            or not output.target_end.eq(output.target_start+pd.Timedelta(hours=1)).all()
            or (output.max_feature_bucket_end>output.origin_utc).any()
            or (output.feature_eligible.eq(True)&output.max_feature_bucket_end.isna()).any()):
        raise ValueError('feature cutoff or target mapping violates origin safety')
    if (not output.label.notna().eq(output.label_status.eq('AVAILABLE')).all()
            or output.loc[output.target_end>test_end,'label'].notna().any()
            or not output.loc[output.target_end>test_end,'label_status'].eq('WITHHELD_WINDOW').all()):
        raise ValueError('test boundary labels were not withheld')
    for column in ('label','point',*BASELINES,'lower','upper'):
        values=output[column].dropna().to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values<0).any():
            raise ValueError('invalid nonnegative trajectory value')
    available=output.point.notna()
    if not available.eq(output.prediction_status.eq('AVAILABLE')).all():
        raise ValueError('prediction eligibility status differs')
    complete=available.groupby([output[c] for c in KEYS[:-1]]).transform('all')
    if not complete.eq(output.trajectory_status.eq('COMPLETE')).all():
        raise ValueError('trajectory completeness status differs')
    if calibration['status']!='AVAILABLE' or len(calibration['groups'])!=48:
        raise ValueError('INSUFFICIENT_CALIBRATION')
    for (direction,lead),group in output.groupby(['direction','lead']):
        if not group.selected_predictor.eq(winners[direction]).all():
            raise ValueError('prediction differs from frozen winner')
        if winners[direction]=='point' and (not group.fit_cutoff_utc.eq(fit_cutoff).all()
                or (group.fit_cutoff_utc>group.origin_utc).any()):
            raise ValueError('fit cutoff differs from frozen predictor')
        cal=calibration['groups'][f'{direction}_{lead}']
        if cal['status']!='AVAILABLE' or cal['radius']<0 or not np.isfinite(cal['radius']):
            raise ValueError('INSUFFICIENT_CALIBRATION')
        np.testing.assert_array_equal(group.lower.to_numpy(),(group.point-cal['radius']).clip(lower=0).to_numpy())
        np.testing.assert_array_equal(group.upper.to_numpy(),(group.point+cal['radius']).to_numpy())
        if not group.calibration_n.eq(cal['n']).all() or not group.nominal_coverage.eq(.8).all():
            raise ValueError('interval lineage differs')
    return dict(scheduled=expected,available_labels=int(output.label.notna().sum()),
        withheld_boundary_labels=int((output.target_end>test_end).sum()),
        available_predictions=int(available.sum()),complete_trajectories=int(complete.sum()//24),
        label_exclusions={str(k):int(v) for k,v in output.label_status.value_counts().items()},
        prediction_exclusions={str(k):int(v) for k,v in output.prediction_status.value_counts().items()},
        origin_start=start.isoformat(),origin_end=end.isoformat(),status='PASS_EXACT_PROJECTION')


def metric_sums(rows, volume_bands):
    """Pool sufficient statistics, never average daily WAPE or daily RMSE."""
    work=rows.copy()
    work['all']='ALL'
    work['month']=work.target_start.dt.strftime('%Y-%m')
    work['season']=work.target_start.dt.month.map({1:'DJF',2:'DJF',3:'MAM',4:'MAM',5:'MAM',
        6:'JJA',7:'JJA',8:'JJA',9:'SON',10:'SON',11:'SON',12:'DJF'})
    work['volume']=work.source_station_id.map(volume_bands)
    if work.volume.isna().any():raise ValueError('missing frozen training-volume band')
    common=work[['label','point',*BASELINES]].notna().all(axis=1)
    interval=work[['label','point','lower','upper']].notna().all(axis=1)
    summaries=[]
    for predictor in ('point',*BASELINES):
        terms=work[['direction','lead','source_station_id','all','month','season','volume']].copy()
        error=work[predictor]-work.label
        terms['scheduled']=1;terms['n']=common.astype('int64')
        terms['actual_sum']=work.label.where(common,0.)
        terms['absolute_error_sum']=error.abs().where(common,0.)
        terms['squared_error_sum']=error.pow(2).where(common,0.)
        terms['error_sum']=error.where(common,0.)
        # Interval support is reported separately from the all-baselines comparison population.
        selected=interval if predictor=='point' else pd.Series(False,index=work.index)
        terms['interval_n']=selected.astype('int64')
        terms['covered']=(selected&work.label.between(work.lower,work.upper)).astype('int64')
        terms['width_sum']=(work.upper-work.lower).where(selected,0.)
        for dimension in ('all','source_station_id','volume','month','season'):
            group=terms.groupby(['direction','lead',dimension],sort=True)[SUMS].sum().reset_index()
            group=group.rename(columns={dimension:'group'})
            group['dimension']=dimension;group['predictor']=predictor;summaries.append(group)
    return pd.concat(summaries,ignore_index=True)[GROUP_KEYS+SUMS]


def finalize_sums(sums):
    result=sums.groupby(GROUP_KEYS,sort=True)[SUMS].sum().reset_index()
    denominator=result.n.where(result.n>0)
    result['excluded']=result.scheduled-result.n
    result['mae']=result.absolute_error_sum/denominator
    result['rmse']=np.sqrt(result.squared_error_sum/denominator)
    result['bias']=result.error_sum/denominator
    result['wape_percent']=100*result.absolute_error_sum/result.actual_sum.where(result.actual_sum>0)
    result['wape_status']=np.where(result.n.eq(0),'NO_ELIGIBLE_ROWS',
        np.where(result.actual_sum.eq(0),'N/A_ZERO_DENOM','AVAILABLE'))
    result['coverage']=result.covered/result.interval_n.where(result.interval_n>0)
    result['mean_width']=result.width_sum/result.interval_n.where(result.interval_n>0)
    return result
