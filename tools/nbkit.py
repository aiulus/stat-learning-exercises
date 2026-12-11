"""Shared helpers for the exercise and solution notebooks.

Cell tags carry the structure of a solution notebook:

- ``title``: the title cell (rewritten for the exercise and the solution version),
- ``setup``: the setup cell (imports, seaborn in the browser, data in Colab),
- ``task``:  task text (Markdown),
- ``given``: code from the sheet that students need (data loading, data generation).

Untagged cells are the solution. ``make_exercises.py`` derives an exercise
notebook from a solution notebook by keeping the tagged cells and replacing each
run of solution cells by one empty cell.
"""

import re
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell

from sheets import DATA_URL, sheet

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

KERNELSPEC = {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"}
LANGUAGE_INFO = {"name": "python"}

STRUCTURE_TAGS = ("title", "setup", "task", "given")


def tags(cell):
    return cell.get("metadata", {}).get("tags", [])


def tagged(cell, tag):
    return tag in tags(cell)


NOTE_MARKERS = ("**How to work:**", "**Worked solution.**")


def title_note(sheet_id, variant):
    if variant == "exercise":
        return (
            "**How to work:** run the setup cell first, then write your code in the empty cells. "
            f"Try each task before you look at the worked solution in `solutions/{sheet_id}_solution.ipynb`. "
            "This is optional practice; nothing is graded."
        )
    return (
        "**Worked solution.** The task text is repeated above each answer. "
        f"The exercise version without answers is `exercises/{sheet_id}_exercise.ipynb`."
    )


def title_base(source):
    """The title and introduction of a title cell, without the note for the exercise or solution version."""
    cut = min((source.find(m) for m in NOTE_MARKERS if m in source), default=len(source))
    return source[:cut].rstrip()


def title_cell(sheet_id, variant, base):
    return new_markdown_cell(f"{base}\n\n{title_note(sheet_id, variant)}", metadata={"tags": ["title"]})


def setup_source(sheet_id):
    """Source of the setup cell: imports, seaborn in the browser, and missing data files downloaded from the site."""
    meta = sheet(sheet_id)
    lines = [
        "# Setup: run this cell first. It works in the browser, in Google Colab and in a local Jupyter.",
        "import sys",
        "from pathlib import Path",
        "",
        "import numpy as np",
        "import pandas as pd",
        "import matplotlib.pyplot as plt",
    ]
    lines += [
        "",
        'if sys.platform == "emscripten":  # in the browser',
        "    import warnings",
        "",
        '    warnings.filterwarnings("ignore", message="JsProxy")  # a harmless notice of the browser\'s Python',
    ]
    if meta.get("seaborn"):
        lines += [
            "    import piplite",
            "",
            '    await piplite.install("seaborn")  # installed on first use',
            "import seaborn as sns",
        ]
    example = f'  # folder with the data files, e.g. DATA / "{meta["data"][0]}"' if meta["data"] else ""
    lines += ["", f'DATA = Path("../data"){example}']
    if meta["data"]:
        names = ", ".join(f'"{name}"' for name in meta["data"])
        lines += [
            f"DATA_FILES = [{names}]",
            "if not all((DATA / name).exists() for name in DATA_FILES):  # e.g. in Colab: download them once",
            "    DATA.mkdir(parents=True, exist_ok=True)",
            "    for name in DATA_FILES:",
            f'        url = f"{DATA_URL}/{{name}}"',
            '        if sys.platform == "emscripten":  # in a browser that cannot show the files to Python',
            "            from pyodide.http import pyfetch",
            "",
            "            response = await pyfetch(url)",
            "            (DATA / name).write_bytes(await response.bytes())",
            "        else:",
            "            import urllib.request",
            "",
            "            urllib.request.urlretrieve(url, DATA / name)",
        ]
    return "\n".join(lines)


def setup_cell(sheet_id):
    return new_code_cell(setup_source(sheet_id), metadata={"tags": ["setup"]})


def task_cell(text, key):
    return new_markdown_cell(text, metadata={"tags": ["task"], "task": key})


def given_cell(text, key):
    return new_code_cell(text, metadata={"tags": ["given"], "task": key})


def clean_metadata(nb):
    """Keep only the notebook metadata that matters (no Colab or author metadata)."""
    nb.metadata = nbformat.NotebookNode({"kernelspec": KERNELSPEC, "language_info": LANGUAGE_INFO})
    for cell in nb.cells:
        keep = {k: v for k, v in cell.get("metadata", {}).items() if k in ("tags", "task")}
        cell.metadata = nbformat.NotebookNode(keep)
    return nb


def clear_outputs(cell):
    if cell.cell_type == "code":
        cell.outputs = []
        cell.execution_count = None
    return cell


def read(path):
    return nbformat.read(path, as_version=4)


def write(nb, path):
    nb.nbformat, nb.nbformat_minor = 4, 5
    for i, cell in enumerate(nb.cells):  # stable cell ids keep diffs small
        cell["id"] = f"c{i:03d}"
    nbformat.validate(nb)
    nbformat.write(nb, path)
