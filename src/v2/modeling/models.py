"""Bounded direction-specific fitting and complete direct-horizon prediction."""

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from src.v2.forecasting.folds import hour


NUMERIC_FEATURES = {'lag_1', 'lag_24', 'lag_168', 'rolling_mean_24', 'rolling_mean_168',
                    'recent_average', 'lead', 'target_local_hour', 'target_local_weekday',
                    'target_utc_offset_seconds'}
KEYS = ['source_station_id', 'direction', 'origin_utc', 'lead']


def _validate(rows, direction):
    if direction not in {'arrivals', 'departures'} or not rows['direction'].eq(direction).all():
        raise ValueError('direction-specific rows required')
    if not rows['source_station_id'].map(lambda s: isinstance(s, str) and bool(s)).all():
        raise ValueError('source IDs must remain nonempty strings')
    for column in ('origin_utc', 'target_start', 'target_end', 'max_feature_bucket_end'):
        if not isinstance(rows[column].dtype, pd.DatetimeTZDtype) or rows[column].isna().any():
            raise ValueError('timezone-aware nonmissing timestamps required')
    if ((rows['max_feature_bucket_end'] > rows['origin_utc']).any()
            or not rows['origin_utc'].eq(rows['origin_utc'].dt.floor('h')).all()):
        raise ValueError('future or invalid origin feature history')
    if (not rows['lead'].isin(range(1,25)).all() or rows.duplicated(KEYS).any()
            or not rows['target_start'].eq(rows['origin_utc']+pd.to_timedelta(rows['lead']-1,unit='h')).all()
            or not rows['target_end'].eq(rows['origin_utc']+pd.to_timedelta(rows['lead'],unit='h')).all()):
        raise ValueError('invalid or duplicate direct-horizon keys')
    history = (NUMERIC_FEATURES - {'lead', 'target_local_hour', 'target_local_weekday',
                                  'target_utc_offset_seconds'}) & set(rows.columns)
    if (rows.groupby(KEYS[:-1])[sorted(history) + ['feature_eligible', 'max_feature_bucket_end']]
            .nunique(dropna=False).gt(1).any().any()):
        raise ValueError('historical features must remain origin-frozen across leads')


def fit_model(rows, estimator, features, cutoff, direction, *, max_rows):
    """Fit only mature, eligible labels; the caller enforces its execution grant."""
    hour(cutoff)
    features = tuple(features)
    if not features or len(set(features)) != len(features) or not set(features) <= NUMERIC_FEATURES:
        raise ValueError('unapproved or duplicate numeric feature')
    if type(max_rows) is not int or max_rows <= 0 or len(rows) > max_rows:
        raise ValueError('training matrix exceeds bounded row allowance')
    _validate(rows, direction)
    selected = rows.loc[rows['feature_eligible'].eq(True) & rows['label'].notna()
        & (rows['origin_utc'] < cutoff) & (rows['target_end'] <= cutoff)]
    if selected.empty:
        raise ValueError('no mature eligible training labels')
    if (not np.isfinite(selected[list(features)].to_numpy(dtype=float)).all()
            or not np.isfinite(selected['label'].to_numpy(dtype=float)).all()
            or (selected['label'] < 0).any()):
        raise ValueError('invalid eligible training feature or label')
    # IDs are categories; a numeric-looking station ID is never a measured quantity.
    transform = ColumnTransformer([('station', OneHotEncoder(handle_unknown='ignore', sparse_output=False),
                                    ['source_station_id']), ('numeric', 'passthrough', list(features))])
    pipeline = make_pipeline(transform, clone(estimator))
    pipeline.fit(selected[['source_station_id', *features]], selected['label'])
    return dict(pipeline=pipeline, features=features, fit_cutoff=cutoff, direction=direction,
                training_rows=len(selected), station_categories=sorted(selected['source_station_id'].unique()),
                clipping='max(0,p_raw)', unseen_station_policy='all-zero station encoding; numeric features retained')


def predict_trajectory(model, rows):
    """Prediction eligibility uses origin-time features, never future labels."""
    _validate(rows, model['direction'])
    if (rows['origin_utc'] < model['fit_cutoff']).any():
        raise ValueError('model was fitted after requested origin')
    groups = rows.groupby(['source_station_id', 'direction', 'origin_utc'], sort=False)
    if not groups.size().eq(24).all():
        raise ValueError('FORECAST_MODEL_INCOMPLETE')
    columns = list(model['features'])
    valid = rows['feature_eligible'].eq(True) & np.isfinite(rows[columns].to_numpy(dtype=float)).all(axis=1)
    # A partial trajectory remains scheduled but cannot masquerade as a complete forecast.
    valid = valid.groupby([rows[c] for c in KEYS[:-1]]).transform('all')
    out = rows[KEYS+['target_start', 'target_end']].copy()
    out['point'] = np.nan
    out['status'] = 'FORECAST_FEATURES_INELIGIBLE'
    if valid.any():
        prediction = np.asarray(model['pipeline'].predict(rows.loc[valid, ['source_station_id', *columns]]), dtype=float)
        if len(prediction) != int(valid.sum()) or not np.isfinite(prediction).all():
            raise ValueError('FORECAST_MODEL_INCOMPLETE')
        out.loc[valid, 'point'] = np.maximum(0.0, prediction)
        out.loc[valid, 'status'] = 'AVAILABLE'
    out['fit_cutoff_utc'] = model['fit_cutoff']
    return out
