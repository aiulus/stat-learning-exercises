"""Run the notebooks with the local Python: a check that they run, and fresh outputs.

    python tools/run_notebooks.py                 # solutions (saved with outputs) and exercises (checked only)
    python tools/run_notebooks.py PE05 PE07       # selected sheets

Solution notebooks are saved with their outputs; their check() cells run in strict
mode, so a failing test stops the run. Exercise notebooks are run only to check the
setup and the given code, and are not saved.
"""

import os
import re
import sys
import time

from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

import nbkit
from sheets import notebook_sheets

#: local paths that must not end up in saved outputs (warnings print file paths)
PATH_PATTERN = re.compile(r"(/[\w.\-]+)+/site-packages/")


def scrub_outputs(nb):
    for cell in nb.cells:
        for out in cell.get("outputs", []):
            if out.get("output_type") == "stream":
                out["text"] = PATH_PATTERN.sub("…/site-packages/", out["text"])
            elif "data" in out and "text/plain" in out["data"]:
                out["data"]["text/plain"] = PATH_PATTERN.sub("…/site-packages/", out["data"]["text/plain"])
    return nb


def run(path, save, timeout=900):
    # In the solution notebooks every check must pass: strict mode turns a failed check into an error.
    if save:
        os.environ["SLCHECK_STRICT"] = "1"
    else:
        os.environ.pop("SLCHECK_STRICT", None)
    nb = nbkit.read(path)
    client = NotebookClient(
        nb,
        timeout=timeout,
        kernel_name="python3",
        record_timing=False,
        resources={"metadata": {"path": str(path.parent)}},
    )
    start = time.time()
    try:
        client.execute()
    except CellExecutionError as err:
        return False, time.time() - start, str(err)
    if save:
        nbkit.clean_metadata(nb)
        nbkit.write(scrub_outputs(nb), path)
    return True, time.time() - start, ""


def main(ids):
    ids = ids or [s["id"] for s in notebook_sheets()]
    failures = 0
    for sheet_id in ids:
        for variant, save in (("solution", True), ("exercise", False)):
            folder = "solutions" if variant == "solution" else "exercises"
            path = nbkit.CONTENT / folder / f"{sheet_id}_{variant}.ipynb"
            ok, seconds, message = run(path, save)
            print(f"{sheet_id} {variant:8s} {'ok   ' if ok else 'ERROR'} {seconds:6.1f} s", flush=True)
            if not ok:
                failures += 1
                print(message[-3000:])
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
