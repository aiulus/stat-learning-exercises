"""Shared helpers for the exercise and solution notebooks.

Cell tags carry the structure of a solution notebook:

- ``title``: the title cell (rewritten for the exercise and the solution version),
- ``setup``: the setup cell (imports, packages in the browser, data files, the checker),
- ``task``:  task text (Markdown); its metadata ``task`` holds the task id, e.g. "2.2",
- ``given``: code from the sheet that students need (data loading, data generation),
- ``check``: a ``check("2.2")`` cell that runs the automatic tests of a task,
- ``extra``: starts a part that only the solution notebook has (a bonus demo); it and
  the untagged cells after it are left out of the exercise notebook.

Untagged cells are the solution. ``make_exercises.py`` derives an exercise
notebook from a solution notebook by keeping the tagged cells and replacing each
run of solution cells according to the kind of the task (see tools/slcheck):
an empty code cell for Code and Explore tasks, an answer cell and a collapsible
model answer for Think tasks.
"""

import copy
import json
import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, rwbase

from sheets import CHECKER_PIP, DATA_URL, sheet

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
CHECKER_SRC = ROOT / "tools" / "slcheck"

KERNELSPEC = {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"}
LANGUAGE_INFO = {"name": "python"}

STRUCTURE_TAGS = ("title", "setup", "task", "given", "check")


def tags(cell):
    return cell.get("metadata", {}).get("tags", [])


def tagged(cell, tag):
    return tag in tags(cell)


def registry():
    """The checker's task registry (tools/slcheck), imported from the source tree."""
    if str(CHECKER_SRC) not in sys.path:
        sys.path.insert(0, str(CHECKER_SRC))
    from slcheck.core import REGISTRY, tasks

    tasks("PE01")  # imports the sheet modules
    return REGISTRY


def graded(sheet_id) -> bool:
    """Whether the sheet's tasks are registered with the checker."""
    return sheet_id in registry()


# ---------------------------------------------------------------------------------------- title cell

NOTE_MARKERS = ("**How to work:**", "**Worked solution.**")


def title_note(sheet_id, variant):
    if variant == "exercise":
        if graded(sheet_id):
            return (
                "**How to work:** run the setup cell first, then solve the tasks in the empty cells. "
                "🧪 *Code* tasks end with a `check(\"…\")` cell that tests your code and shows a green/red score; "
                "once all tests of a task pass, `solution(\"…\")` shows the model solution. "
                "💭 *Think* tasks have a model answer to unfold below your own; 📊 *Explore* tasks are plots and open analyses. "
                "★ marks the difficulty, the minutes are a rough guide. `progress()` shows the whole sheet. "
                "This is optional practice; nothing is graded or sent anywhere."
            )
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


# ---------------------------------------------------------------------------------------- setup cell


def setup_source(sheet_id):
    """Source of the setup cell: imports, packages in the browser, the checker, missing data files."""
    meta = sheet(sheet_id)
    checked = graded(sheet_id)
    lines = [
        "# Setup: run this cell first. It works in the browser, in Google Colab and in a local Jupyter.",
        "import sys",
        "from pathlib import Path",
        "",
        "import numpy as np",
        "import pandas as pd",
        "import matplotlib.pyplot as plt",
        "",
    ]
    packages = [p for p, wanted in (("seaborn", meta.get("seaborn")), ("slcheck", checked)) if wanted]
    lines += [
        'if sys.platform == "emscripten":  # in the browser',
        "    import warnings",
        "",
        '    warnings.filterwarnings("ignore", message="JsProxy")  # a harmless notice of the browser\'s Python',
    ]
    if packages:
        lines += [
            "    import piplite",
            "",
            f"    await piplite.install({packages!r})  # installed from this site on first use",
        ]
    if checked:
        lines += [
            'elif Path("../slcheck").is_dir():  # the downloaded zip includes the checker',
            '    sys.path.insert(0, str(Path("..").resolve()))',
            "else:  # Colab or another Jupyter: install the checker if it is missing",
            "    try:",
            "        import slcheck",
            "    except ModuleNotFoundError:",
            "        import importlib",
            "        import subprocess",
            "",
            f'        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "{CHECKER_PIP}"], check=True)',
            "        importlib.invalidate_caches()",
        ]
    if meta.get("seaborn"):
        lines += ["import seaborn as sns"]
    if checked:
        lines += [
            "import slcheck",
            "from slcheck import bonus, check, progress, solution",
            "",
            f'slcheck.use("{sheet_id}")',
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


# ---------------------------------------------------------------------------------------- task cells


def task_label(sheet_id, task_id):
    """The label line of a registered task, or None."""
    task = registry().get(sheet_id, {}).get(task_id)
    return task.label() if task else None


def with_label(source, sheet_id, task_id):
    """Task text whose first line is the task's current label (for registered tasks)."""
    label = task_label(sheet_id, task_id)
    if label is None:
        return source
    first, _, rest = source.partition("\n")
    if first.startswith(f"**{task_id}**"):
        return f"{label}\n{rest}" if rest else label
    return f"{label}\n\n{source}"


def task_cell(text, key):
    return new_markdown_cell(text, metadata={"tags": ["task"], "task": key})


def given_cell(text, key):
    return new_code_cell(text, metadata={"tags": ["given"], "task": key})


def check_cell(task_id):
    return new_code_cell(f'check("{task_id}")', metadata={"tags": ["check"], "task": task_id})


def extra_cell(text):
    return new_markdown_cell(text, metadata={"tags": ["extra"]})


# ---------------------------------------------------------------------------------------- notebooks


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


def _join_outputs(nb):
    """Store every output text as one string.

    On disk, nbformat splits texts into lists of lines. JupyterLite renders a list-valued HTML
    output joined with commas (a row of stray commas above every pandas table), so outputs are
    kept whole; sources stay split, which keeps diffs readable.
    """
    for cell in nb["cells"]:
        for out in cell.get("outputs", []):
            if isinstance(out.get("text"), list):
                out["text"] = "".join(out["text"])
            data = out.get("data", {})
            for mime, value in data.items():
                if isinstance(value, list) and not mime.endswith("json"):
                    data[mime] = "".join(value)
    return nb


def write(nb, path):
    nb.nbformat, nb.nbformat_minor = 4, 5
    for i, cell in enumerate(nb.cells):  # stable cell ids keep diffs small
        cell["id"] = f"c{i:03d}"
    nbformat.validate(nb)
    nb = rwbase.strip_transient(rwbase.split_lines(copy.deepcopy(nb)))
    text = json.dumps(_join_outputs(nb), indent=1, sort_keys=True, separators=(",", ": "), ensure_ascii=False)
    Path(path).write_text(text + "\n", encoding="utf-8")
