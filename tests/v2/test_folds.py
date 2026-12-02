from datetime import datetime, timedelta, timezone

import pytest

from src.v2.forecasting.folds import EvaluationPlan, RollingFold, TimeBlock

UTC = timezone.utc
O = datetime(2026, 2, 2, tzinfo=UTC)


def plan():
    return EvaluationPlan(
        (TimeBlock('train', O-timedelta(days=20), O),
         TimeBlock('validation', O, O+timedelta(days=2)),
         TimeBlock('calibration', O+timedelta(days=2), O+timedelta(days=3)),
         TimeBlock('test', O+timedelta(days=3), O+timedelta(days=4))),
        (RollingFold('v1', O, O, O+timedelta(days=1)),
         RollingFold('v2', O+timedelta(days=1), O+timedelta(days=1), O+timedelta(days=2))), O)


def test_fold_roles_are_origin_based_and_validation_is_after_cohort_freeze():
    p = plan()
    assert p.role(O) == 'validation'
    assert p.role(O-timedelta(hours=1)) == 'train'
    assert p.role(O+timedelta(days=3)) == 'test'
    assert p.validation_fold(O+timedelta(days=1)) == 'v2'
    with pytest.raises(ValueError, match='cohort'):
        EvaluationPlan(p.blocks, p.folds, O+timedelta(hours=1))


def test_fold_validation_rejects_overlap_gaps_and_future_fit_cutoffs():
    p = plan()
    with pytest.raises(ValueError, match='coverage'):
        EvaluationPlan(p.blocks, p.folds[:1], O)
    with pytest.raises(ValueError, match='cutoff'):
        RollingFold('bad', O+timedelta(hours=1), O, O+timedelta(days=1))
    with pytest.raises(ValueError, match='UTC'):
        TimeBlock('train', O.replace(tzinfo=None), O)
