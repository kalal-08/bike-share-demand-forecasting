from copy import deepcopy
import hashlib
import json
import time

import pytest

from scripts.stage0_snapshot import save_json
from scripts.stage7_zone_synthetic import SyntheticMeter,instrument,fixture_readers


def meter_at(path):
    path.mkdir()
    auth=dict(scope='SYNTHETIC_FIXTURE_ONLY',activated_epoch=time.time(),limits=dict(solver_calls=1,
        admission_calls=1,replay_calls=1,synthetic_trip_records=10,forecast_cells=1000,derived_rows=1000000,metadata_bytes=1000))
    save_json(path/'authorization.json',auth)
    save_json(path/'budget.json',dict(status='ACTIVE',authorization_sha256=hashlib.sha256((path/'authorization.json').read_bytes()).hexdigest(),reservations={}))
    return SyntheticMeter(path)


def test_reservation_refusal_preserves_failed_charges(tmp_path):
    meter=meter_at(tmp_path/'meter')
    meter.reserve('solver_calls',1)
    with pytest.raises(RuntimeError,match='solver_calls ceiling'):meter.reserve('solver_calls',1)
    assert json.loads(meter.path.read_text())['reservations']['solver_calls']==1
    assert meter.budget['reservations']['solver_calls']==1


def test_expired_or_modified_authority_is_rejected(tmp_path):
    meter=meter_at(tmp_path/'meter')
    meter.auth['activated_epoch']-=1801
    with pytest.raises(RuntimeError,match='clock'):meter.reserve('solver_calls',1)
    auth=meter.work/'authorization.json';auth.write_text('{}')
    with pytest.raises((ValueError,KeyError)):SyntheticMeter(meter.work)


def test_synthetic_loader_refuses_outside_namespace(tmp_path):
    meter=meter_at(tmp_path/'meter')
    external=tmp_path/'source.parquet';external.write_text('not a payload')
    with pytest.raises(ValueError,match='authentic'):meter.authenticate(dict(path=str(external)),tmp_path)


def test_native_reader_bypasses_are_rejected_before_open(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    import pyarrow.dataset as ds
    meter=meter_at(tmp_path/'meter')
    with fixture_readers(meter.work,meter):
        for reader in (pq.read_table,pq.ParquetDataset,ds.dataset,pa.OSFile,pa.memory_map,pa.input_stream):
            with pytest.raises(PermissionError,match='unsupported native'):
                reader('must-not-be-opened.parquet')
        with pytest.raises(PermissionError,match='fixture namespace'):
            pq.ParquetFile(tmp_path/'outside.parquet')
