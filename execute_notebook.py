"""以当前解释器启动全新内核，清空旧输出，成功后才写回。"""
from pathlib import Path
import asyncio
import sys
import nbformat
from nbclient import NotebookClient
from jupyter_client import AsyncKernelManager

root = Path(__file__).resolve().parent


def execute():
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    file = root / 'admissions.ipynb'
    nb = nbformat.read(file, as_version=4)
    for cell in nb.cells:
        if cell.cell_type == 'code':
            cell.outputs = []
            cell.execution_count = None
    km = AsyncKernelManager(kernel_name='python3')
    km.kernel_spec.argv[0] = sys.executable
    client = NotebookClient(nb, km=km, timeout=180, allow_errors=False,
                            resources={'metadata': {'path':str(root)}}, record_timing=False)
    client.execute(cleanup_kc=True)
    for cell in nb.cells:
        cell.metadata = {}
        if cell.cell_type == 'code':
            assert cell.execution_count and not any(o.output_type == 'error' for o in cell.outputs)
    nb.metadata = {'kernelspec': {'name':'python3', 'language':'python','display_name':'Python 3'}}
    nbformat.validate(nb)
    nbformat.write(nb, file)
    print('Notebook OK:', len(nb.cells), 'cells,', sum(c.cell_type=='code' for c in nb.cells), 'executed')


if __name__ == '__main__':
    execute()
