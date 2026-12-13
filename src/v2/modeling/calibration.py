"""Nominal 80% absolute-residual intervals for one declared calibration group."""

import math


def _nonnegative(value):
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError('finite nonnegative counts and predictions required')
    return value


def fit_interval(observed, predicted):
    """Caller supplies eligible calibration-only pairs from the same frozen predictor."""
    errors = sorted(abs(_nonnegative(y) - _nonnegative(p))
                    for y, p in zip(observed, predicted, strict=True))
    n = len(errors)
    # Exact integer arithmetic avoids rounding a required rank down at 80% boundaries.
    rank = (4 * (n + 1) + 4) // 5
    available = rank <= n
    return dict(status='AVAILABLE' if available else 'INSUFFICIENT_CALIBRATION',
                nominal=0.8, n=n, rank=rank, radius=errors[rank-1] if available else None)


def apply_interval(point, calibration):
    point = _nonnegative(point)
    if calibration['status'] == 'INSUFFICIENT_CALIBRATION':
        return None, None
    if calibration['status'] != 'AVAILABLE' or calibration['nominal'] != 0.8:
        raise ValueError('unsupported calibration policy')
    radius = _nonnegative(calibration['radius'])
    return max(0.0, point - radius), point + radius


def calibrate_supported_group(rows, policy):
    """Assess one bounded direction/lead group under an explicitly supplied policy."""
    import pandas as pd

    names=('pairs','origins','days','ids')
    if any(type(policy.get('min_'+k)) is not int or policy['min_'+k]<=0 for k in names):
        raise ValueError('explicit positive calibration support thresholds required')
    if (rows[['direction','lead']].drop_duplicates().shape[0]>1
            or not rows['direction'].isin(['arrivals','departures']).all()
            or not rows['lead'].isin(range(1,25)).all()):
        raise ValueError('one valid direction/lead group required')
    if (rows[['source_station_id','origin_utc']].isna().any().any()
            or rows.duplicated(['source_station_id','origin_utc']).any()):
        raise ValueError('missing or duplicate calibration keys')
    if not isinstance(rows['origin_utc'].dtype,pd.DatetimeTZDtype):
        raise ValueError('timezone-aware calibration origins required')
    eligible=rows.dropna(subset=['label','point'])
    support=dict(pairs=len(eligible),origins=int(eligible.origin_utc.nunique()),
        days=int(eligible.origin_utc.dt.tz_convert('UTC').dt.floor('D').nunique()),
        ids=int(eligible.source_station_id.nunique()))
    result=fit_interval(eligible.label,eligible.point)
    failed=[k for k in names if support[k]<policy['min_'+k]]
    if failed:
        result.update(status='INSUFFICIENT_CALIBRATION',radius=None)
    result.update(support=support,failed_support=failed,policy=dict(policy),scheduled=len(rows),
                  excluded=len(rows)-len(eligible),
                  zero_activity_fraction=float(eligible.label.eq(0).mean()) if len(eligible) else None)
    return result
