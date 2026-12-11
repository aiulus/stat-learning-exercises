"""Where progress is kept.

In the browser (JupyterLite), Python runs in a web worker that cannot reach the
page's storage, so each check sends a small script with its output that writes
the result to ``localStorage`` under KEY; the landing page reads the same key.
Elsewhere (Colab, a local Jupyter) progress goes to a JSON file in the home folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

KEY = "stat-learning-exercises:progress"
FILE = Path.home() / ".slcheck" / "progress.json"


def in_browser() -> bool:
    return sys.platform == "emscripten"


class Store:
    def __init__(self):
        self.session: dict[str, dict[str, list]] = {}

    def _load_file(self) -> dict:
        try:
            return json.loads(FILE.read_text())
        except (OSError, ValueError):
            return {}

    def record(self, sheet: str, task_id: str, passed: int, total: int) -> None:
        self.session.setdefault(sheet, {})[task_id] = [passed, total]
        if in_browser():
            return
        data = self._load_file()
        data.setdefault(sheet, {})[task_id] = [passed, total]
        try:
            FILE.parent.mkdir(parents=True, exist_ok=True)
            FILE.write_text(json.dumps(data, indent=1))
        except OSError:
            pass

    def status(self, sheet: str) -> dict:
        """task id -> [passed, total], from this session and, outside the browser, earlier ones."""
        merged = {} if in_browser() else dict(self._load_file().get(sheet, {}))
        merged.update(self.session.get(sheet, {}))
        return merged


def record_script(sheet, task_id, passed, total, target, celebration_html="") -> str:
    """JavaScript that stores one result in localStorage and, if given, shows the celebration.

    Whether to celebrate is decided in Python, from the checks of this session, like bonus():
    the kernel cannot read localStorage, so a completion found there could not unlock the bonus.
    """
    js = json.dumps
    show = (
        f"var el=document.getElementById({js(target)});if(el){{el.innerHTML={js(celebration_html)};}}"
        if celebration_html
        else ""
    )
    return (
        "<script>(function(){"
        f"var KEY={js(KEY)},sheet={js(sheet)},id={js(task_id)};"
        "var s={};try{s=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch(e){s={};}"
        f"s[sheet]=s[sheet]||{{}};s[sheet][id]=[{passed},{total}];"
        "try{localStorage.setItem(KEY,JSON.stringify(s));}catch(e){}"
        f"{show}"
        "})();</script>"
    )


def progress_script(sheet, target) -> str:
    """JavaScript that fills the progress table from localStorage (results of earlier sessions too)."""
    js = json.dumps
    return (
        "<script>(function(){"
        f"var KEY={js(KEY)},sheet={js(sheet)},root=document.getElementById({js(target)});if(!root)return;"
        "var s={};try{s=(JSON.parse(localStorage.getItem(KEY)||'{}')||{})[sheet]||{};}catch(e){return;}"
        "function pie(p,t){var r=23,c=2*Math.PI*r,f=t?p/t:0;"
        "return '<span style=\"display:inline-flex;align-items:center;gap:6px\"><svg width=\"22\" height=\"22\" "
        "viewBox=\"0 0 58 58\"><circle cx=\"29\" cy=\"29\" r=\"23\" fill=\"none\" stroke=\"'+(t?'#d64545':'#e3e6ea')+'\" "
        "stroke-width=\"9\"/>'+(p?'<circle cx=\"29\" cy=\"29\" r=\"23\" fill=\"none\" stroke=\"#2e9d58\" "
        "stroke-width=\"9\" stroke-dasharray=\"'+(f*c).toFixed(2)+' '+c.toFixed(2)+'\" transform=\"rotate(-90 29 29)\"/>':'')"
        "+'</svg><span>'+p+'/'+t+'</span></span>';}"
        "root.querySelectorAll('td[data-task]').forEach(function(td){var v=s[td.getAttribute('data-task')];"
        "if(v&&td.textContent.indexOf('—')<0){td.innerHTML=pie(v[0],v[1]);}});"
        "})();</script>"
    )
