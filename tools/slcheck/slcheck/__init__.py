"""Automatic checks for the statistical learning programming exercises.

In a notebook, the setup cell does

    import slcheck
    from slcheck import bonus, check, progress, solution

    slcheck.use("PE02")

and then

    check("1.1")      # runs the tests of task 1.1 on what you defined in the notebook
    solution("1.1")   # the model solution, once all tests of task 1.1 pass
    progress()        # all tasks of the sheet, with your results
    bonus()           # a bonus challenge, once every check of the sheet passes

The tests run on your own computer, in this notebook. They are there to help you;
nothing is sent anywhere or graded.
"""

from __future__ import annotations

import json
import os
import uuid
from importlib import resources

from . import render
from .core import REGISTRY, run, tasks
from .store import Store, in_browser, progress_script, record_script

__all__ = ["use", "check", "solution", "progress", "bonus", "REGISTRY"]
__version__ = "0.1.0"

_STORE = Store()
_ACTIVE = {"sheet": None}
#: sheet id -> Markdown text of the bonus challenge (filled by the sheet modules)
BONUS: dict[str, str] = {}


def _namespace() -> dict:
    try:
        from IPython import get_ipython

        shell = get_ipython()
        if shell is not None:
            return shell.user_ns
    except ImportError:
        pass
    import __main__

    return vars(__main__)


def _show(html_text: str, plain: str) -> None:
    try:
        from IPython.display import HTML, display

        display(HTML(html_text))
    except ImportError:
        print(plain)


def _show_markdown(text: str) -> None:
    try:
        from IPython.display import Markdown, display

        display(Markdown(text))
    except ImportError:
        print(text)


def _sheet() -> str:
    if _ACTIVE["sheet"] is None:
        raise RuntimeError('Run the setup cell first (it calls slcheck.use("PE…")).')
    return _ACTIVE["sheet"]


def _task(task_id: str):
    sheet_tasks = tasks(_sheet())
    task_id = str(task_id)
    if task_id not in sheet_tasks:
        raise KeyError(f"{_sheet()} has no task {task_id!r}; tasks: {', '.join(sheet_tasks)}")
    return sheet_tasks[task_id]


def _solutions() -> dict:
    try:
        return json.loads(resources.files("slcheck").joinpath("_solutions.json").read_text())
    except (FileNotFoundError, OSError, ValueError):
        return {}


def _complete(sheet: str) -> bool:
    status = _STORE.status(sheet)
    needed = [t.id for t in tasks(sheet).values() if t.checkable]
    return bool(needed) and all(i in status and status[i][1] > 0 and status[i][0] == status[i][1] for i in needed)


def use(sheet: str) -> None:
    """Choose the sheet whose tasks check(), solution() and progress() refer to."""
    tasks(sheet)  # raises for an unknown sheet
    _ACTIVE["sheet"] = sheet


def check(task_id) -> None:
    """Run the tests of one task on the functions and variables you defined, and show the result."""
    task = _task(task_id)
    if not task.checkable:
        _show(
            f"<div>Task {task.id} is a {task.kind} task: nothing to check automatically. "
            f'Compare with the model answer: <code>solution("{task.id}")</code>.</div>',
            f"Task {task.id} has no automatic check.",
        )
        return
    results, missing = run(task, _namespace())
    passed, total = sum(r.ok for r in results), len(results)
    unlocked = f'Compare with the model solution: <code>solution("{task.id}")</code>'
    out = render.report(task, results, missing, unlocked)
    if not missing:
        sheet = task.sheet
        _STORE.record(sheet, task.id, passed, total)
        uid = uuid.uuid4().hex[:10]
        # celebrate when this check completes the sheet; not in the solution runs, whose outputs are published
        party = passed == total and _complete(sheet) and not os.environ.get("SLCHECK_STRICT")
        celebration = render.celebration(sheet, uid) if party else ""
        if in_browser():  # the result also goes to the browser's storage, for the landing page
            target = f"cel-{uid}"
            out += f'<div id="{target}"></div>' + record_script(sheet, task.id, passed, total, target, celebration)
        else:
            out += celebration
    _show(out, render.text_report(task, results, missing))
    if os.environ.get("SLCHECK_STRICT") and (missing or passed < total):
        raise AssertionError(render.text_report(task, results, missing))


def solution(task_id, force: bool = False) -> None:
    """Show the model solution of a task: for a checked task once all its tests pass (or with force=True)."""
    task = _task(task_id)
    entry = _solutions().get(task.sheet, {}).get(task.id, {})
    if task.checkable and not force:
        status = _STORE.status(task.sheet).get(task.id)
        if not (status and status[1] > 0 and status[0] == status[1]):
            _show(
                f'<div>🔒 The model solution of task {task.id} unlocks when all its tests pass: '
                f'run <code>check("{task.id}")</code>. Stuck? <code>solution("{task.id}", force=True)</code> '
                f"shows it anyway.</div>",
                f"Locked: pass check({task.id!r}) first, or call solution({task.id!r}, force=True).",
            )
            return
    parts = []
    if entry.get("code"):
        parts.append(f"**Model solution, task {task.id}**\n\n```python\n{entry['code']}\n```")
    if entry.get("notes"):
        parts.append(entry["notes"])
    _show_markdown("\n\n".join(parts) if parts else f"No model solution stored for task {task.id}.")


def progress() -> None:
    """Show all tasks of the sheet: kind, difficulty, time and your check results."""
    sheet = _sheet()
    status = _STORE.status(sheet)
    rows = [(t, status.get(t.id)) for t in tasks(sheet).values()]
    uid = uuid.uuid4().hex[:10]
    out = render.progress_table(sheet, rows, uid)
    if in_browser():
        out += progress_script(sheet, f"pg-{uid}")
    lines = [f"{t.id}: {t.kind}, {s[0]}/{s[1]}" if s else f"{t.id}: {t.kind}" for t, s in rows]
    _show(out, "\n".join(lines))


def bonus() -> None:
    """A bonus challenge, unlocked when every automatic check of the sheet passes."""
    sheet = _sheet()
    text = BONUS.get(sheet)
    if not text:
        _show("<div>No bonus challenge for this sheet (yet).</div>", "No bonus challenge for this sheet.")
    elif not _complete(sheet):
        _show(
            "<div>🔒 The bonus challenge unlocks when every automatic check of this sheet passes "
            "(in this session): run the <code>check(…)</code> cells.</div>",
            "Locked: pass every check of the sheet first.",
        )
    else:
        _show_markdown(f"### 🎁 Bonus challenge\n\n{text}")
