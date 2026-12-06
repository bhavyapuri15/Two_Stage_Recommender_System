"""Execute the R1 notebook with this project's interpreter and a local kernel."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / 'outputs/.matplotlib'))
os.environ.setdefault('XDG_CACHE_HOME', str(ROOT / 'outputs/.cache'))
os.environ.setdefault('IPYTHONDIR', str(ROOT / 'outputs/.ipython'))
os.environ.setdefault('JUPYTER_RUNTIME_DIR', str(ROOT / 'outputs/.jupyter/runtime'))

import nbformat
from nbclient import NotebookClient
from jupyter_client import AsyncKernelManager
from jupyter_client.kernelspec import KernelSpecManager

from recsys.runlog import log_run


def main() -> None:
    kernels = ROOT / 'outputs/.jupyter/kernels'
    spec = kernels / 'hm-r1'
    spec.mkdir(parents=True, exist_ok=True)
    (spec / 'kernel.json').write_text(json.dumps({
        'argv': [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'],
        'display_name': 'H&M R1 (.venv)', 'language': 'python'}))
    path = ROOT / 'notebooks/eda.ipynb'
    notebook = nbformat.read(path, as_version=4)
    manager = AsyncKernelManager(kernel_name='hm-r1',
                                 kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(kernels)]))
    client = NotebookClient(notebook, km=manager, timeout=300, kernel_name='hm-r1',
                            resources={'metadata': {'path': str(ROOT)}})
    try:
        client.execute(cleanup_kc=True)
    except Exception as exc:
        log_run(ROOT, 'R1 notebook execution failed', {}, {'error_type': type(exc).__name__},
                'Notebook execution failed; successful execution not claimed.')
        raise
    notebook.metadata.kernelspec = {'name': 'python3', 'display_name': 'Python 3 (.venv)', 'language': 'python'}
    nbformat.write(notebook, path)
    log_run(ROOT, 'R1 notebook execution', {}, {'code_cells_executed': sum(c.cell_type == 'code' for c in notebook.cells)},
            'All notebook cells executed using the project .venv; development EDA only.')
    print('Executed notebooks/eda.ipynb')


if __name__ == '__main__':
    main()
