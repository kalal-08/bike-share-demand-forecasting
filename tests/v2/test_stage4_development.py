import pytest

from src.v2.modeling.consumer import ConsumerGuard
from test_stage4_consumer import setup_collection


def test_development_join_reads_only_explicit_admitted_member(tmp_path):
    from src.v2.modeling.development import read_partition
    _,consumer,_=setup_collection(tmp_path);g=ConsumerGuard(consumer)
    frame=read_partition(g,'part_0000',('lag_1','recent_average','lead'))
    assert len(frame)==96 and 'recent_average' in frame and 'max_feature_bucket_end' in frame
    assert g.budget['counters']['input_rows']==100
    with pytest.raises(ValueError):read_partition(g,'outside',('lag_1','lead'))
