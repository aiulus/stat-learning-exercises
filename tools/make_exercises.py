"""Derive the exercise notebooks from the solution notebooks.

    python tools/make_exercises.py            # all sheets
    python tools/make_exercises.py PE05       # one sheet

Keeps the cells tagged title/setup/task/given, drops their outputs, and replaces
every run of solution cells by one empty cell (a code cell if the run contained
code, otherwise a Markdown cell for a written answer). Also rewrites the setup
cell of every solution notebook from tools/sheets.py (data files, seaborn,
repository URL), so a change there reaches all notebooks.

Edit the solution notebooks, including the task text in them; never edit the
exercise notebooks by hand.
"""

import sys

from nbformat.v4 import new_code_cell, new_markdown_cell

import nbkit
from sheets import notebook_sheets


def refresh_setup(solution, sheet_id):
    """Rewrite the setup cell from sheets.py; return True if it changed."""
    setup = next(c for c in solution.cells if "setup" in nbkit.tags(c))
    source = nbkit.setup_source(sheet_id)
    changed = setup.source != source
    setup.source = source
    return changed


def make_exercise(sheet_id):
    solution_path = nbkit.CONTENT / "solutions" / f"{sheet_id}_solution.ipynb"
    solution = nbkit.read(solution_path)
    if refresh_setup(solution, sheet_id):
        nbkit.write(solution, solution_path)
        print(f"{sheet_id}: setup cell of the solution notebook updated")
    cells, removed, seen_task = [], [], False

    def flush():
        if removed and seen_task:
            if any(c.cell_type == "code" for c in removed):
                cells.append(new_code_cell(""))
            else:
                cells.append(new_markdown_cell("*Your answer:*"))
        removed.clear()

    for cell in solution.cells:
        cell_tags = nbkit.tags(cell)
        if "title" in cell_tags:
            flush()
            cells.append(nbkit.title_cell(sheet_id, "exercise", nbkit.title_base(cell.source)))
        elif any(t in cell_tags for t in nbkit.STRUCTURE_TAGS):
            flush()
            seen_task = seen_task or "task" in cell_tags
            cells.append(nbkit.clear_outputs(cell.copy()))
        else:
            removed.append(cell)
    flush()

    solution.cells = cells
    nbkit.clean_metadata(solution)
    nbkit.write(solution, nbkit.CONTENT / "exercises" / f"{sheet_id}_exercise.ipynb")
    return len(cells)


def main(ids):
    for sheet_id in ids or [s["id"] for s in notebook_sheets()]:
        n = make_exercise(sheet_id)
        print(f"{sheet_id}: exercise notebook with {n} cells")


if __name__ == "__main__":
    main(sys.argv[1:])
