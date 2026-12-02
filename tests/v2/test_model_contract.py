import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor


def rows():
    origin = pd.Timestamp('2026-01-01T00:00:00Z')
    return pd.DataFrame([dict(source_station_id='0001', direction='arrivals', origin_utc=origin,
        lead=h, target_start=origin+pd.Timedelta(hours=h-1), target_end=origin+pd.Timedelta(hours=h),
        max_feature_bucket_end=origin, feature_eligible=True, lag_1=1, label=2) for h in range(1,25)])


def test_mature_training_labels_only_and_fixed_model_future_mutation():
    from src.v2.modeling.models import fit_model, predict_trajectory
    training = rows()
    # h1 is mature at this cutoff; all other labels must be excluded from fitting.
    training.loc[training.lead>1, 'label'] = 999999
    cutoff = pd.Timestamp('2026-01-01T01:00:00Z')
    model = fit_model(training, DummyRegressor(), ('lag_1',), cutoff, 'arrivals', max_rows=100)
    prediction = rows(); prediction['origin_utc'] += pd.Timedelta(days=2)
    for k in ('target_start', 'target_end', 'max_feature_bucket_end'):
        prediction[k] += pd.Timedelta(days=2)
    result = predict_trajectory(model, prediction)
    assert len(result)==24 and result['point'].tolist()==[2.0]*24
    prediction['label']=123456
    pd.testing.assert_frame_equal(result, predict_trajectory(model, prediction))
    assert model['training_rows']==1


def test_reject_incomplete_trajectory_and_leaking_feature(tmp_path):
    from src.v2.modeling.models import fit_model, predict_trajectory
    data=rows(); cutoff=pd.Timestamp('2026-01-03T00:00:00Z')
    with pytest.raises(ValueError, match='feature'):
        fit_model(data, DummyRegressor(), ('label',), cutoff, 'arrivals', max_rows=100)
    model=fit_model(data, DummyRegressor(), ('lag_1',), cutoff, 'arrivals', max_rows=100)
    data['origin_utc'] += pd.Timedelta(days=3)
    for k in ('target_start','target_end','max_feature_bucket_end'):
        data[k] += pd.Timedelta(days=3)
    with pytest.raises(ValueError, match='INCOMPLETE'):
        predict_trajectory(model, data.iloc[:-1])
    data.loc[0,'max_feature_bucket_end'] += pd.Timedelta(hours=1)
    with pytest.raises(ValueError, match='future'):
        predict_trajectory(model, data)


def test_history_cannot_change_across_leads():
    from src.v2.modeling.models import fit_model
    data=rows(); data.loc[1, 'lag_1']=100
    with pytest.raises(ValueError, match='origin-frozen'):
        fit_model(data, DummyRegressor(), ('lag_1',), pd.Timestamp('2026-01-03T00:00:00Z'), 'arrivals', max_rows=100)
