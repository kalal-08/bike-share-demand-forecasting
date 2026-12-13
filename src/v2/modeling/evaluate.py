"""Compare predictors on exactly the same declared origin/lead cells."""

import numpy as np

from src.evaluate import mae, rmse, wape
from src.v2.modeling.models import KEYS


def matched_metrics(rows, predictors):
    """Input is an already lineage-checked, one-to-one joined comparison table."""
    predictors=tuple(predictors)
    if not predictors or len(set(predictors)) != len(predictors) or 'label' in predictors:
        raise ValueError('unique prediction columns required')
    if rows[KEYS].isna().any().any() or rows.duplicated(KEYS).any():
        raise ValueError('missing or duplicate comparison keys')
    for column in ('label', *predictors):
        values=rows[column].dropna().to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError('finite nonnegative comparison values required')
    results=[]
    for (direction,lead), group in rows.groupby(['direction','lead'], sort=True):
        selected=group.dropna(subset=['label', *predictors])
        n=len(selected); actual=selected['label'].to_numpy(dtype=float); denominator=float(actual.sum())
        for name in predictors:
            prediction=selected[name].to_numpy(dtype=float)
            error=prediction-actual
            results.append(dict(predictor=name,direction=direction,lead=int(lead),population='COMMON',
                scheduled=len(group),n=n,excluded=len(group)-n,sum_actual=denominator,
                absolute_error_sum=float(np.abs(error).sum()),squared_error_sum=float((error**2).sum()),
                bias=float(error.mean()) if n else None,mae=mae(actual,prediction) if n else None,
                rmse=rmse(actual,prediction) if n else None,
                wape_percent=wape(actual,prediction) if n and denominator else None,
                wape_status='NO_ELIGIBLE_ROWS' if not n else 'N/A_ZERO_DENOM' if not denominator else 'AVAILABLE'))
    return results
