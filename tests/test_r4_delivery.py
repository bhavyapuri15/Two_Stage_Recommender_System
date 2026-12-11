"""Notebook syntax and the actual private GPU export boundary."""
import ast
import importlib.util
import json
from pathlib import Path
import zipfile

import nbformat
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from recsys.data import STORED_SCHEMA


def test_gpu_notebook_is_valid_and_has_explanations():
    book=nbformat.read('notebooks/two_tower_gpu.ipynb',as_version=4)
    nbformat.validate(book)
    for i,cell in enumerate(book.cells):
        if cell.cell_type=='code':
            ast.parse(cell.source)
            assert book.cells[i-1].cell_type=='markdown'
            assert cell.execution_count is None and cell.outputs==[]


def test_export_excludes_sealed_tree_and_stats(tmp_path,source_factory):
    spec=importlib.util.spec_from_file_location('export_r4','scripts/export_r4_development.py')
    exporter=importlib.util.module_from_spec(spec);spec.loader.exec_module(exporter)
    root=tmp_path/'prepared';root.mkdir()
    source=source_factory([(w,1,w,.1) for w in range(1,12)])
    manifest={'format_version':1,'last_date':str(source.calendar.last_date),'weeks':source.calendar.as_dict(),
        'development':{'subset_weekly_rows':{f'W{w}':1 for w in range(1,12)}},'heldout':{'forbidden':'must not export'}}
    (root/'manifest.json').write_text(json.dumps(manifest));(root/'_SUCCESS').touch()
    # A symlink to a missing sealed location is never traversed.
    (root/'heldout').symlink_to(tmp_path/'never-open-this')
    for w in range(1,12):
        folder=root/'subset'/f'week={w:02d}';folder.mkdir(parents=True)
        table=pa.Table.from_pandas(source.frame[source.frame['week']==w],schema=STORED_SCHEMA,preserve_index=False)
        pq.write_table(table,folder/'part-0.parquet')
    target=tmp_path/'private.zip'
    assert exporter.export_bundle(root,target)==11
    with zipfile.ZipFile(target) as archive:
        assert len(archive.namelist())==13
        assert not any('heldout' in n or 'week=12' in n for n in archive.namelist())
        assert 'heldout' not in json.loads(archive.read('r4-development/manifest.json'))
    with pytest.raises(FileExistsError):
        exporter.export_bundle(root,target)
