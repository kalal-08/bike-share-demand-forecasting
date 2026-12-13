"""Bounded official-source transfer with durable entity and prefix authentication."""

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError('archive redirect is not authorized')


def _open(request):
    return urllib.request.build_opener(_NoRedirect).open(request,timeout=30)


def download(target,work,metadata,charge,guard,*,max_attempts=3):
    """Resume only the authenticated prefix of one pinned strong HTTP entity."""
    target,work=Path(target),Path(work)
    if type(max_attempts) is not int or max_attempts <= 0:
        raise ValueError('archive attempts require a positive bounded integer')
    partial=target.with_suffix(target.suffix+'.october.partial')
    authority=work/'transfer_preflight.json';checkpoint=work/'transfer_prefix.json'
    accepted=work/'transfer_complete.json'
    url=urlsplit(metadata['url'])
    if (url.scheme!='https' or url.netloc!='s3.amazonaws.com' or not url.path.startswith('/tripdata/')
            or url.query or url.fragment or type(metadata['bytes']) is not int or metadata['bytes']<=0
            or not metadata['etag'].startswith('"') or not metadata['etag'].endswith('"')):
        raise ValueError('transfer requires a bounded official URL and strong entity validator')
    if accepted.exists():
        proof=json.loads(accepted.read_text())
        if (proof['metadata']!=metadata or proof['path']!=str(target.resolve())
                or target.stat().st_size!=proof['bytes'] or digest(target,guard)!=proof['sha256']):
            raise ValueError('accepted transfer cache differs')
        return proof
    if authority.exists():
        if json.loads(authority.read_text())!=dict(metadata=metadata,target=str(target.resolve())):
            raise ValueError('transfer preflight differs')
    else:
        if target.exists() or partial.exists():raise ValueError('unanchored existing archive or partial')
        save_json(authority,dict(metadata=metadata,target=str(target.resolve())))
    if target.exists():
        if not checkpoint.exists():raise ValueError('unanchored final archive')
        saved=json.loads(checkpoint.read_text())
        if (saved['bytes']!=metadata['bytes'] or target.stat().st_size!=saved['bytes']
                or digest(target,guard)!=saved['sha256']):
            raise ValueError('final archive checkpoint differs')
    else:
        if partial.exists():
            if not checkpoint.exists():raise ValueError('unanchored partial archive')
            saved=json.loads(checkpoint.read_text())
            if partial.stat().st_size!=saved['bytes'] or digest(partial,guard)!=saved['sha256']:
                raise ValueError('partial prefix authentication failed')
        for attempt in range(len(list(work.glob('transfer-attempt-*.json')))+1,max_attempts+1):
            guard()
            offset=partial.stat().st_size if partial.exists() else 0
            if offset==metadata['bytes']:break
            if offset>metadata['bytes']:raise ValueError('partial exceeds pinned entity size')
            headers={'If-Match':metadata['etag'],'Accept-Encoding':'identity'}
            if offset:headers['Range']=f'bytes={offset}-'
            # Finish local work before opening a response whose socket can time out.
            sha=hashlib.sha256()
            if offset:
                with partial.open('rb') as prefix:
                    while block:=prefix.read(1024*1024):guard();sha.update(block)
            charge('archive_requests',1)
            save_json(work/f'transfer-attempt-{attempt}.json',dict(offset=offset,headers=headers,epoch=time.time()))
            try:
                response=_open(urllib.request.Request(metadata['url'],headers=headers))
            except urllib.error.HTTPError as exc:
                raise ValueError(f'archive HTTP status {exc.code}; no blind retry') from exc
            except OSError as exc:
                save_json(work/f'transfer-failure-{attempt}.json',dict(error=str(exc),offset=offset))
                continue
            with response:
                expected_status=206 if offset else 200
                if (response.status!=expected_status or response.headers.get('ETag')!=metadata['etag']
                        or int(response.headers.get('Content-Length','-1'))!=metadata['bytes']-offset
                        or response.headers.get('Content-Encoding','identity')!='identity'
                        or (offset and response.headers.get('Content-Range')!=f'bytes {offset}-{metadata["bytes"]-1}/{metadata["bytes"]}')):
                    raise ValueError('archive status, entity or resume range differs')
                with partial.open('ab' if offset else 'xb') as stream:
                    while offset<metadata['bytes']:
                        guard();size=min(1024*1024,metadata['bytes']-offset)
                        charge('payload',size)
                        try:
                            block=response.read(size)
                            if not block:raise OSError('archive ended before declared size')
                        except OSError as exc:
                            save_json(work/f'transfer-failure-{attempt}.json',dict(error=str(exc),offset=offset))
                            break
                        if len(block)>size:raise ValueError('archive response exceeded bounded read')
                        stream.write(block);stream.flush();os.fsync(stream.fileno())
                        sha.update(block);offset+=len(block)
                        save_json(checkpoint,dict(bytes=offset,sha256=sha.hexdigest(),metadata=metadata))
                    if offset==metadata['bytes']:break
        if not partial.exists() or partial.stat().st_size!=metadata['bytes']:
            raise ValueError('archive attempt limit exhausted; partial evidence retained')
        if digest(partial,guard)!=json.loads(checkpoint.read_text())['sha256']:
            raise ValueError('completed prefix authentication failed')
        partial.rename(target)
    proof=dict(metadata=metadata,path=str(target.resolve()),bytes=target.stat().st_size,
        sha256=digest(target,guard),provider_checksum='NOT_VERIFIED',
        remote_byte_identity='HTTP_STRONG_ETAG_AND_LENGTH_NOT_PROVIDER_SHA256')
    save_json(accepted,proof)
    return proof
