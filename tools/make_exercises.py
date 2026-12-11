"""Derive the exercise notebooks from the solution notebooks.

    python tools/make_exercises.py            # all sheets
    python tools/make_exercises.py PE05       # one sheet

For every sheet it
- rewrites the setup cell of the solution notebook from tools/sheets.py and, for
  sheets with automatic checks, the label line of each task from tools/slcheck,
- writes the exercise notebook: tagged cells are kept (without outputs), each run of
  solution cells is replaced according to the task's kind (Code and Explore: an
  empty code cell; Think: an answer cell and a collapsible model answer), and parts
  tagged ``extra`` are left out,
- collects the model solutions of checked sheets into tools/slcheck/slcheck/_solutions.json,
  which solution() shows once a task's tests pass.

Edit the solution notebooks, including the task text in them; never edit the
exercise notebooks or _solutions.json by hand.
"""

import json
import sys

from nbformat.v4 import new_code_cell, new_markdown_cell

import nbkit
from sheets import notebook_sheets

SOLUTIONS_JSON = nbkit.CHECKER_SRC / "slcheck" / "_solutions.json"


def refresh(solution, sheet_id):
    """Rewrite the setup cell and the task labels; return True if anything changed."""
    changed = False
    for cell in solution.cells:
        if "setup" in nbkit.tags(cell):
            source = nbkit.setup_source(sheet_id)
        elif "task" in nbkit.tags(cell) and cell.metadata.get("task"):
            source = nbkit.with_label(cell.source, sheet_id, cell.metadata["task"])
        else:
            continue
        if cell.source != source:
            cell.source = source
            changed = True
    return changed


def model_answer(run):
    """A Think task's model answer as Markdown: its Markdown cells, and its code as code blocks."""
    parts = []
    for c in run:
        parts.append(c.source if c.cell_type == "markdown" else f"```python\n{c.source}\n```")
    return "\n\n".join(parts)


def make_exercise(sheet_id):
    solution_path = nbkit.CONTENT / "solutions" / f"{sheet_id}_solution.ipynb"
    solution = nbkit.read(solution_path)
    if refresh(solution, sheet_id):
        nbkit.write(solution, solution_path)
        print(f"{sheet_id}: setup cell or task labels of the solution notebook updated")

    registered = nbkit.registry().get(sheet_id, {})
    cells, run, solutions = [], [], {}
    state = {"task": None, "seen_task": False, "extra": False, "after_check": False}

    def flush():
        current = state["task"]
        task = registered.get(current)
        if run and task is not None:
            entry = solutions.setdefault(current, {"code": "", "notes": ""})
            for c in run:
                key = "code" if c.cell_type == "code" else "notes"
                entry[key] = f"{entry[key]}\n\n{c.source}" if entry[key] else c.source
        if run and state["seen_task"] and not state["after_check"]:
            if task is not None and task.kind == "think":
                cells.append(new_markdown_cell("*Your answer:*"))
                cells.append(
                    new_markdown_cell(
                        f"<details><summary>Show the model answer</summary>\n\n{model_answer(run)}\n\n</details>"
                    )
                )
            elif any(c.cell_type == "code" for c in run) or (task is not None and task.kind != "think"):
                cells.append(new_code_cell(""))
            else:
                cells.append(new_markdown_cell("*Your answer:*"))
        run.clear()

    for cell in solution.cells:
        cell_tags = nbkit.tags(cell)
        if "extra" in cell_tags:
            flush()
            state["extra"] = True
        elif "title" in cell_tags:
            flush()
            cells.append(nbkit.title_cell(sheet_id, "exercise", nbkit.title_base(cell.source)))
        elif any(t in cell_tags for t in nbkit.STRUCTURE_TAGS):
            flush()
            state["extra"] = False
            state["after_check"] = "check" in cell_tags  # notes after a check cell are not a new answer
            if "task" in cell_tags:
                state["task"] = cell.metadata.get("task")
                state["seen_task"] = True
            cells.append(nbkit.clear_outputs(cell.copy()))
        elif not state["extra"]:
            run.append(cell)
    flush()

    exercise = solution.copy()
    exercise.cells = cells
    nbkit.clean_metadata(exercise)
    nbkit.write(exercise, nbkit.CONTENT / "exercises" / f"{sheet_id}_exercise.ipynb")
    return len(cells), solutions


def main(ids):
    ids = ids or [s["id"] for s in notebook_sheets()]
    try:
        stored = json.loads(SOLUTIONS_JSON.read_text())
    except (OSError, ValueError):
        stored = {}
    for sheet_id in ids:
        n, solutions = make_exercise(sheet_id)
        if nbkit.graded(sheet_id):
            stored[sheet_id] = solutions
        print(f"{sheet_id}: exercise notebook with {n} cells")
    stored = {k: stored[k] for k in sorted(stored) if nbkit.graded(k)}
    SOLUTIONS_JSON.write_text(json.dumps(stored, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
