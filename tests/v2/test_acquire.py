"""HTTP acquisition failures cannot concatenate unrelated objects or erase debt."""

import hashlib
import io
import json
import urllib.error

import pytest


class Response(io.BytesIO):
    def __init__(self, data, status, headers):
        super().__init__(data); self.status=status; self.headers=headers


def test_transfer_is_bounded_and_authenticated_cache_uses_no_network(tmp_path, monkeypatch):
    from src.v2.data import acquire
    data=b'zip payload'
    calls=[]; charges=[]
    def opened(request):
        calls.append(dict(request.headers))
        return Response(data,200,{'Content-Length':str(len(data)),'ETag':'"same"'})
    monkeypatch.setattr(acquire,'_open',opened)
    work=tmp_path/'work'; work.mkdir(); target=tmp_path/'raw.zip'
    meta=dict(url='https://s3.amazonaws.com/tripdata/202410-citibike-tripdata.zip',bytes=len(data),etag='"same"')
    proof=acquire.download(target,work,meta,lambda *args:charges.append(args),lambda:None)
    assert target.read_bytes()==data and proof['sha256']==hashlib.sha256(data).hexdigest()
    assert charges==[('archive_requests',1),('payload',len(data))]
    monkeypatch.setattr(acquire,'_open',lambda request:pytest.fail('cache caused network request'))
    assert acquire.download(target,work,meta,lambda *args:pytest.fail('cache charged payload'),lambda:None)==proof
    assert len(calls)==1


def test_transport_resume_requires_exact_range_and_same_entity(tmp_path,monkeypatch):
    from src.v2.data import acquire
    class Broken(Response):
        def read(self,n=-1):
            if self.tell():raise OSError('transport interrupted')
            return super().read(3)
    responses=[Broken(b'abcdef',200,{'Content-Length':'6','ETag':'"same"'}),
        Response(b'def',206,{'Content-Length':'3','Content-Range':'bytes 3-5/6','ETag':'"same"'})]
    requests=[];charges=[]
    def opened(request):
        requests.append(dict(request.headers)); return responses.pop(0)
    monkeypatch.setattr(acquire,'_open',opened)
    work=tmp_path/'work';work.mkdir()
    proof=acquire.download(tmp_path/'raw.zip',work,dict(url='https://s3.amazonaws.com/tripdata/a.zip',
        bytes=6,etag='"same"'),lambda *a:charges.append(a),lambda:None)
    assert proof['bytes']==6 and requests[1]['Range']=='bytes=3-'
    assert sum(n for kind,n in charges if kind=='archive_requests')==2
    assert len(list(work.glob('transfer-failure-*.json')))==1


def test_wrong_resume_and_unknown_existing_file_fail_closed(tmp_path,monkeypatch):
    from src.v2.data import acquire
    work=tmp_path/'work';work.mkdir();target=tmp_path/'raw.zip';target.write_bytes(b'unknown')
    with pytest.raises(ValueError,match='unanchored'):
        acquire.download(target,work,dict(url='https://s3.amazonaws.com/tripdata/a.zip',bytes=7,etag='"a"'),
            lambda *a:None,lambda:None)
    assert target.read_bytes()==b'unknown'


def test_resume_cannot_append_a_full_or_different_entity_response(tmp_path,monkeypatch):
    from src.v2.data import acquire
    from scripts.stage0_snapshot import save_json
    target=tmp_path/'raw.zip';partial=target.with_suffix('.zip.october.partial')
    work=tmp_path/'work';work.mkdir();partial.write_bytes(b'abc')
    meta=dict(url='https://s3.amazonaws.com/tripdata/a.zip',bytes=6,etag='"same"')
    save_json(work/'transfer_preflight.json',dict(metadata=meta,target=str(target.resolve())))
    save_json(work/'transfer_prefix.json',dict(bytes=3,sha256=hashlib.sha256(b'abc').hexdigest(),metadata=meta))
    monkeypatch.setattr(acquire,'_open',lambda request:Response(b'abcdef',200,{'Content-Length':'6','ETag':'"other"'}))
    with pytest.raises(ValueError,match='resume range differs'):
        acquire.download(target,work,meta,lambda *args:None,lambda:None)
    assert partial.read_bytes()==b'abc' and not target.exists()


def test_resume_hashes_retained_prefix_before_opening_http_response(tmp_path, monkeypatch):
    from pathlib import Path
    from scripts.stage0_snapshot import save_json
    from src.v2.data import acquire

    work = tmp_path/'work'; work.mkdir()
    target = tmp_path/'raw.zip'
    partial = target.with_suffix('.zip.october.partial')
    partial.write_bytes(b'abc')
    meta = dict(url='https://s3.amazonaws.com/tripdata/a.zip', bytes=6, etag='"same"')
    save_json(work/'transfer_preflight.json', dict(metadata=meta, target=str(target.resolve())))
    save_json(work/'transfer_prefix.json', dict(bytes=3,
        sha256=hashlib.sha256(b'abc').hexdigest(), metadata=meta))
    response = Response(b'def', 206, {'Content-Length':'3',
        'Content-Range':'bytes 3-5/6', 'ETag':'"same"'})
    response_open = False
    original_open = Path.open

    def file_open(path, mode='r', *args, **kwargs):
        # Local prefix hashing must not leave an established HTTP body idle.
        if path == partial and mode == 'rb' and response_open and not response.closed:
            pytest.fail('retained prefix read while HTTP response is open')
        return original_open(path, mode, *args, **kwargs)

    def opened(request):
        nonlocal response_open
        response_open = True
        return response

    monkeypatch.setattr(Path, 'open', file_open)
    monkeypatch.setattr(acquire, '_open', opened)
    result = acquire.download(target, work, meta, lambda *args: None, lambda: None)
    assert result['sha256'] == hashlib.sha256(b'abcdef').hexdigest()
    assert target.read_bytes() == b'abcdef'
