"""Directory-level ownership must preserve exact physical accounting."""

from src.v2.data.april_pilot import disk_census


def test_census_handles_spill_directory_disappearing_after_discovery(tmp_path,monkeypatch):
    import os
    temporary=tmp_path/'duckdb_tmp';temporary.mkdir()
    (tmp_path/'retained').write_bytes(b'abc')
    original=os.scandir
    def disappearing(directory):
        if str(directory)==str(temporary):
            temporary.rmdir()
            raise FileNotFoundError(str(directory))
        return original(directory)
    monkeypatch.setattr(os,'scandir',disappearing)
    assert disk_census(tmp_path,(tmp_path,))==(3,3,0,{tmp_path:3})


def test_census_supports_exact_file_ownership(tmp_path):
    owned = tmp_path / 'owned.tmp'
    owned.write_bytes(b'12345')
    (tmp_path / 'unowned').write_bytes(b'123')
    assert disk_census(tmp_path, (owned,)) == (8, 5, 5, {owned: 5})


def test_census_counts_a_file_named_duckdb_tmp_as_temporary(tmp_path):
    (tmp_path / 'duckdb_tmp').write_bytes(b'12345')
    assert disk_census(tmp_path, (tmp_path,)) == (5, 5, 5, {tmp_path: 5})


def test_directory_census_counts_all_files_and_only_owned_temporary_files(tmp_path):
    first=tmp_path/'first';second=tmp_path/'second';outside=tmp_path/'outside'
    contents={first/'a':7,first/'nested/b':11,first/'duckdb_tmp/spill':13,
        first/'nested/state-wal':17,second/'item':19,outside/'state.tmp':23,
        tmp_path/'first-other/not-owned':29,tmp_path/'root-file':31}
    for path,size in contents.items():
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'x'*size)
    assert disk_census(tmp_path,(first,second))==(150,67,30,{first:48,second:19})


def test_census_does_not_follow_reparse_points(tmp_path,monkeypatch):
    import os
    from types import SimpleNamespace
    class Entry:
        path=str(tmp_path/'outside-link')
        name='outside-link'
        def stat(self,**kwargs):return SimpleNamespace(st_file_attributes=1024,st_size=999)
        def is_symlink(self):return False
        def is_dir(self,**kwargs):raise AssertionError('must not follow a reparse point')
    class Entries:
        def __enter__(self):return iter([Entry()])
        def __exit__(self,*args):return False
    monkeypatch.setattr(os,'scandir',lambda path:Entries())
    assert disk_census(tmp_path,(tmp_path,))==(0,0,0,{tmp_path:0})


def test_census_tolerates_removed_journal(tmp_path,monkeypatch):
    import os
    class Entry:
        def stat(self,**kwargs):raise FileNotFoundError('journal committed')
    class Entries:
        def __enter__(self):return iter([Entry()])
        def __exit__(self,*args):return False
    monkeypatch.setattr(os,'scandir',lambda path:Entries())
    assert disk_census(tmp_path,(tmp_path,))==(0,0,0,{tmp_path:0})
