import os

import pytest

from rosdep2.cache_tools import write_atomic, write_cache_file
from rosdep2.core import CachePermissionError


def test_failed_cache_replacement_preserves_previous_file(tmp_path, monkeypatch):
    write_cache_file(str(tmp_path), 'source', {'version': 1})
    previous, = tmp_path.iterdir()
    contents = previous.read_bytes()

    def fail(src, dst):
        raise PermissionError('cannot replace cache')

    monkeypatch.setattr(os, 'rename', fail)
    monkeypatch.setattr(os, 'replace', fail)
    with pytest.raises(CachePermissionError, match='cannot replace cache'):
        write_cache_file(str(tmp_path), 'source', {'version': 2})

    assert list(tmp_path.iterdir()) == [previous]
    assert previous.read_bytes() == contents


def test_failed_write_cleans_up_temporary_file(tmp_path):
    index = tmp_path / 'index'
    index.write_text('previous')
    with pytest.raises(TypeError):
        write_atomic(str(index), b'not text')
    assert list(tmp_path.iterdir()) == [index]
    assert index.read_text() == 'previous'


def test_replace_existing_index(tmp_path):
    index = tmp_path / 'index'
    index.write_text('previous')
    write_atomic(str(index), 'updated')
    assert index.read_text() == 'updated'
    assert list(tmp_path.iterdir()) == [index]
