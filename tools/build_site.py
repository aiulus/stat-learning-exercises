"""Build the static site into dist/.

    python tools/build_site.py

- dist/lite/   JupyterLite with the notebooks and data from content/
- dist/index.html   the landing page (from site/index.template.html and tools/sheets.py)
- dist/stat-learning-exercises.zip   all notebooks and data, for local use

The GitHub workflow runs this script and publishes dist/ to GitHub Pages.
"""

import html
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from sheets import BRANCH, COLAB_URL, REPO, SHEETS, SITE_TITLE

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ZIP_NAME = "stat-learning-exercises.zip"
REPO_URL = f"https://github.com/{REPO}"
CHECKER = ROOT / "tools" / "slcheck"


def registry():
    """The checker's task registry: sheet id -> task id -> Task."""
    sys.path.insert(0, str(CHECKER))
    from slcheck.core import REGISTRY, tasks

    tasks("PE01")  # imports the sheet modules
    return REGISTRY


def build_checker_wheel():
    """Build the checker as a wheel into pypi/, from where the browser installs it."""
    for old in (ROOT / "pypi").glob("slcheck-*.whl"):
        old.unlink()
    subprocess.run(
        [sys.executable, "-m", "pip", "wheel", "--no-deps", "-q", "-w", str(ROOT / "pypi"), str(CHECKER)],
        check=True,
    )
    shutil.rmtree(CHECKER / "build", ignore_errors=True)


def build_lite():
    subprocess.run(
        [sys.executable, "-m", "jupyter", "lite", "build", "--contents", "content", "--output-dir", "dist/lite"],
        cwd=ROOT,
        check=True,
    )


def notebook_links(sheet_id, variant):
    folder = "exercises" if variant == "exercise" else "solutions"
    path = f"{folder}/{sheet_id}_{variant}.ipynb"
    return {
        "browser": f"lite/notebooks/index.html?path={path}",
        "colab": f"{COLAB_URL}/{path}",
        "download": f"lite/files/{path}",
    }


def task_mix(tasks):
    """'4 Code · 5 Think · 3 Explore · about 2 h' for a sheet's tasks."""
    counts = {k: sum(t.kind == k for t in tasks.values()) for k in ("code", "think", "explore")}
    parts = [f"{n} {k.capitalize()}" for k, n in counts.items() if n]
    minutes = sum(t.minutes for t in tasks.values())
    time = f"about {minutes} min" if minutes < 90 else f"about {round(minutes / 30) / 2:g} h"
    return " · ".join(parts + [time])


def card(sheet, reg):
    e = html.escape
    sid, title = sheet["id"], sheet["title"]
    graded = sid in reg
    chips = "".join(f"<li>{e(t)}</li>" for t in sheet["topics"])
    head = (
        f'<span class="id">{sid}</span>\n'
        f"        <h3>{e(title)}</h3>\n"
        f"        <p>{e(sheet['summary'])}</p>\n"
        f'        <ul class="chips">{chips}</ul>'
    )
    if graded:
        head += f'\n        <div class="meta"><span class="pg"></span><span>{e(task_mix(reg[sid]))}</span></div>'
    status = sheet.get("status")
    if status == "unavailable":
        return f'      <article class="card muted" id="{sid}">\n        {head}\n      </article>'
    if status == "external":
        actions = f'<div class="row"><a class="btn primary" href="{e(sheet["link"])}">Open the PyTorch tutorial ↗</a></div>'
    else:
        rows = []
        for variant, label, run_label in (("exercise", "Exercise", "Run in browser"), ("solution", "Solution", "Open in browser")):
            links = notebook_links(sid, variant)
            cls = "btn primary" if variant == "exercise" else "btn"
            buttons = (
                f'<a class="{cls}" href="{e(links["browser"])}" aria-label="{run_label}: {sid} {variant}">{run_label}</a>'
                f'<a class="btn" href="{e(links["colab"])}" aria-label="Open in Colab: {sid} {variant}">Colab</a>'
                f'<a class="btn" href="{e(links["download"])}" download aria-label="Download: {sid} {variant}">.ipynb</a>'
            )
            if variant == "solution" and graded:
                buttons = (
                    '<span class="lock">🔒 unlocks when all checks pass · '
                    '<button type="button" class="linkbtn open-anyway">open anyway</button></span>'
                    f'<span class="sol-buttons row" hidden>{buttons}</span>'
                )
            rows.append(f'<div class="row"><span class="label">{label}</span>{buttons}</div>')
        actions = "\n          ".join(rows)
    attrs = f' data-sheet="{sid}"' if graded else ""
    return (
        f'      <article class="card" id="{sid}"{attrs}>\n        {head}\n'
        f'        <div class="actions">\n          {actions}\n        </div>\n      </article>'
    )


def build_landing_page():
    page = (ROOT / "site" / "index.template.html").read_text()
    reg = registry()
    check_meta = {sid: {"checks": [t.id for t in tasks.values() if t.checkable]} for sid, tasks in reg.items()}
    for key, value in {
        "{{SITE_TITLE}}": html.escape(SITE_TITLE),
        "{{ZIP_NAME}}": ZIP_NAME,
        "{{REPO_URL}}": REPO_URL,
        "{{BRANCH}}": BRANCH,
        "{{CARDS}}": "\n".join(card(s, reg) for s in SHEETS),
        "{{CHECK_META}}": json.dumps(check_meta),
    }.items():
        page = page.replace(key, value)
    (DIST / "index.html").write_text(page)
    (DIST / ".nojekyll").write_text("")
    write_favicon(DIST / "favicon.ico")


def write_favicon(path):
    """The icon of the landing page (three dots on navy) as favicon.ico, which JupyterLite's pages request."""
    from PIL import Image, ImageDraw

    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=12, fill="#14284b")
    for (cx, cy), colour in (((18, 44), "#f2a541"), ((32, 28), "#ffffff"), ((48, 18), "#f2a541")):
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=colour)
    img.save(path, sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])


def zip_readme():
    owner, name = REPO.split("/")
    return f"""# {SITE_TITLE}

    exercises/   the tasks, with empty cells for your code: start here
    solutions/   the same tasks with worked solutions and their outputs
    data/        the data files (sources in data/README.md)
    slcheck/     the checker behind check("…") (the notebooks find it here)

To run the notebooks on your computer, with Python 3.10 or newer:

    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
    pip install -r requirements.txt
    jupyter lab

Open a notebook in exercises/ and run its setup cell first.

To run them in the browser instead, with nothing to install: https://{owner}.github.io/{name}/
"""


def build_zip():
    top = Path(ZIP_NAME).stem
    with zipfile.ZipFile(DIST / ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(ROOT / "requirements.txt", f"{top}/requirements.txt")
        zf.writestr(f"{top}/README.md", zip_readme())
        for path in sorted((CHECKER / "slcheck").rglob("*")):  # the checker, next to exercises/
            if path.is_file() and "__pycache__" not in path.parts:
                zf.write(path, f"{top}/slcheck/{path.relative_to(CHECKER / 'slcheck')}")
        for path in sorted((ROOT / "content").rglob("*")):
            if path == ROOT / "content" / "README.md":  # that one describes the browser version
                continue
            if path.is_file() and ".ipynb_checkpoints" not in path.parts:
                zf.write(path, f"{top}/{path.relative_to(ROOT / 'content')}")


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    build_checker_wheel()
    build_lite()
    build_landing_page()
    build_zip()
    print(f"built {DIST}")


if __name__ == "__main__":
    main()
