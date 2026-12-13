import pytest

from test_collections import month_object, publish
from src.v2.data.collections import _chain, _source_rows, _classify, _authenticate
from src.v2.data.research import in_pilot_scope
from test_station_hour import T
from datetime import timedelta
from pathlib import Path
import json
from scripts.stage0_snapshot import ResourceGuard
from src.v2.data.collections import prepare_reader


class Meter:
    def __init__(self,limit=100):self.reserved=0;self.decoded=0;self.probes=0;self.queries=0;self.returned=0;self.limit=limit
    def authenticate(self,pin,root):return _authenticate(pin,root,lambda:None)
    def reserve_source(self,count):self.reserved+=count
    def note_source_decoded(self,count):self.decoded+=count
    def reserve_identity_query(self,count):
        if self.queries>=self.limit:raise RuntimeError('identity query ceiling')
        self.queries+=1;self.probes+=count
    def note_identity_row(self):self.returned+=1


def test_scoped_lookup_sees_later_outside_window_conflict(tmp_path,month_object):
    first=publish(tmp_path,'april',month_object('2026-04',[dict(start_station_id='5276.04',started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')],1))
    final=publish(tmp_path,'later',month_object('2026-11',[dict(start_station_id='OTHER',started_at='2026-11-15 00:00:00',ended_at='2026-11-15 00:10:00')],2),first)
    manifests=_chain(final,lambda:None);meter=Meter()
    selected=manifests[-1]
    work=tmp_path/'reader';work.mkdir()
    reader=prepare_reader(work,json.loads(Path(selected['source_proof']['path']).read_text()),
        ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1),first=1)
    rows=[r for r in _source_rows(selected['objects'],lambda:None,reader,meter=meter)
        if in_pilot_scope(r,{'5276.04'},[(T,T+timedelta(hours=1))])]
    events=list(_classify(rows,manifests,'quality',meter=meter))
    assert len(events)==2 and all(event['row_outcome']=='CONFLICTING_RIDE_ID' for event in events)
    assert meter.reserved==meter.decoded==1
    assert meter.queries==meter.probes==meter.returned==1
    with pytest.raises(RuntimeError,match='query ceiling'):
        list(_classify(rows,manifests,'quality',meter=Meter(0)))
