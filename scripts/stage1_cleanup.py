"""Owner-authorized exact-file cleanup; no directory or recursive deletion path."""

import ctypes
import hashlib
import json
import os
import time
from pathlib import Path

from src.v2.data.collections import _safe


def identity(info):
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]


def append_event(journal, event):
    """Keep a durable intent even if the process exits after the file disappears."""
    with journal.open('a', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(dict(event, observed_epoch=time.time()), sort_keys=True)+'\n')
        stream.flush()
        os.fsync(stream.fileno())


def delete_exact(root, row, journal, *, idle):
    """Delete an already-reviewed file through its exclusive Windows handle."""
    if (row.get('classification') != 'SAFE_DISPOSABLE'
            or row.get('ownership_verified') is not True
            or row.get('dependency_checked') is not True
            or row.get('preservation_required') is not False
            or row.get('dependencies') != []):
        raise ValueError('ownership, dependency or preservation gate is unresolved')
    if not idle():
        raise ValueError('active or uncertain worker state')
    root = Path(root).resolve()
    path = _safe(Path(row['path']), root)
    journal = _safe(Path(journal), root)
    if path == root or path == journal or path.is_dir():
        raise ValueError('cleanup requires a distinct exact file, not a directory')
    event = dict(path=str(path), identity=row['identity'], sha256=row['sha256'])
    if not path.exists():
        result = dict(event, status='ABSENT_NO_ACTION', deleted_bytes=0)
        append_event(journal, result)
        return result
    if identity(path.stat()) != row['identity']:
        raise ValueError('file identity changed since inventory')
    if os.name != 'nt':
        raise ValueError('exclusive Windows deletion is unavailable on this platform')

    import msvcrt
    from ctypes import wintypes
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
        wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.SetFileInformationByHandle.argtypes = [wintypes.HANDLE, ctypes.c_int,
        wintypes.LPVOID, wintypes.DWORD]
    kernel.SetFileInformationByHandle.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    # No sharing prevents deleting a live file; deletion uses this same checked
    # object rather than reopening a name that another process could replace.
    handle = kernel.CreateFileW(str(path), 0x80000000 | 0x10000, 0, None, 3,
        0x00200000, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY)
    except BaseException:
        kernel.CloseHandle(handle)
        raise
    try:
        info = os.fstat(fd)
        if identity(info) != row['identity'] or info.st_nlink != 1:
            raise ValueError('exclusive file identity changed or has multiple links')
        digest = hashlib.sha256()
        while block := os.read(fd, 1024**2):
            digest.update(block)
        if digest.hexdigest() != row['sha256']:
            raise ValueError('file hash changed since inventory')
        if identity(os.fstat(fd)) != row['identity'] or not idle():
            raise ValueError('file identity or worker state changed before deletion')
        append_event(journal, dict(event, status='DELETE_INTENT', bytes=info.st_size))
        disposition = ctypes.c_ubyte(1)
        if not kernel.SetFileInformationByHandle(msvcrt.get_osfhandle(fd), 4,
                ctypes.byref(disposition), ctypes.sizeof(disposition)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        os.close(fd)
    result = dict(event, status='DELETED', deleted_bytes=info.st_size)
    append_event(journal, result)
    return result
