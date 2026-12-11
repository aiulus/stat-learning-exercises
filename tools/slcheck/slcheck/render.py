"""HTML for the check reports: the green/red pie, failed tests with hints, the completion effect."""

from __future__ import annotations

import base64
import html
import math

GREEN = "#2e9d58"
RED = "#d64545"
GREY = "#e3e6ea"
INK = "#1b2330"
MUTED = "#5b6573"
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"


def pie(passed: int, total: int, size: int = 58, label: bool = True) -> str:
    """A ring that is green for the passed share and red for the rest, with the count inside.

    It is an <img> with an SVG data URI: notebook viewers that sanitise HTML (an untrusted
    notebook in JupyterLab, GitHub) drop inline <svg> but keep images.
    """
    svg = pie_svg(passed, total, label)
    data = base64.b64encode(svg.encode()).decode()
    return (
        f'<img src="data:image/svg+xml;base64,{data}" width="{size}" height="{size}" '
        f'alt="{passed} of {total} tests passed" style="flex:none">'
    )


def pie_svg(passed: int, total: int, label: bool = True) -> str:
    r = 23
    c = 2 * math.pi * r
    frac = passed / total if total else 0.0
    base = RED if total else GREY
    green = (
        f'<circle cx="29" cy="29" r="{r}" fill="none" stroke="{GREEN}" stroke-width="9" '
        f'stroke-dasharray="{frac * c:.2f} {c:.2f}" transform="rotate(-90 29 29)"/>'
        if passed
        else ""
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="58" height="58" viewBox="0 0 58 58">'
        f'<circle cx="29" cy="29" r="{r}" fill="none" stroke="{base}" stroke-width="9"/>{green}'
        + (
            f'<text x="29" y="33.5" text-anchor="middle" font-size="13" font-family="{FONT}" fill="{INK}">'
            f"{passed}/{total}</text>"
            if label
            else ""
        )
        + "</svg>"
    )


def report(task, results, missing, unlocked_hint: str) -> str:
    """The output of check(): pie, headline, failed tests with hints, and what to do next."""
    esc = html.escape
    if missing:
        names = ", ".join(f"<code>{esc(n)}</code>" for n in missing)
        return (
            f'<div style="font-family:{FONT};color:{INK};display:flex;gap:14px;align-items:center">'
            f"{pie(0, 0)}<div><b>Task {esc(task.id)}</b> · nothing to check yet: define {names} "
            f"first (and run that cell).</div></div>"
        )
    passed = sum(r.ok for r in results)
    total = len(results)
    failed = [r for r in results if not r.ok]
    if failed:
        items = "".join(
            f'<li style="margin:2px 0"><span style="color:{RED}">✗</span> {esc(r.name)}'
            f'<div style="color:{MUTED};font-size:92%">{esc(r.message)}'
            + (f"<br><i>Hint: {esc(r.hint)}</i>" if r.hint else "")
            + "</div></li>"
            for r in failed[:5]
        )
        more = f'<div style="color:{MUTED}">… and {len(failed) - 5} more</div>' if len(failed) > 5 else ""
        body = f'<ul style="margin:6px 0 0 0;padding-left:18px;list-style:none">{items}</ul>{more}'
        headline = f"<b>Task {esc(task.id)}</b> · {passed} of {total} tests passed"
    else:
        body = f'<div style="color:{MUTED};margin-top:4px">{unlocked_hint}</div>'
        headline = f'<b>Task {esc(task.id)}</b> · all {total} tests passed <span style="color:{GREEN}">✓</span>'
    return (
        f'<div style="font-family:{FONT};color:{INK};display:flex;gap:14px;align-items:flex-start">'
        f"{pie(passed, total)}<div style=\"padding-top:8px\">{headline}{body}</div></div>"
    )


def text_report(task, results, missing) -> str:
    """Plain-text version of the report, for frontends that do not show HTML."""
    if missing:
        return f"Task {task.id}: define {', '.join(missing)} first."
    passed = sum(r.ok for r in results)
    lines = [f"Task {task.id}: {passed} of {len(results)} tests passed"]
    for r in results:
        if not r.ok:
            lines.append(f"  x {r.name}: {r.message}" + (f" (hint: {r.hint})" if r.hint else ""))
    return "\n".join(lines)


def celebration(sheet: str, uid: str) -> str:
    """A short burst of confetti (CSS only) and a message, shown when every check of a sheet passes."""
    colours = ["#f2a541", GREEN, "#1f5fbf", RED, "#8e44ad", "#14284b"]
    pieces = "".join(
        f'<span style="left:{(i * 37) % 100}%;background:{colours[i % len(colours)]};'
        f'animation-delay:{(i % 7) * 0.12:.2f}s;animation-duration:{1.6 + (i % 5) * 0.25:.2f}s"></span>'
        for i in range(36)
    )
    return (
        f"<style>.cf-{uid}{{position:relative;height:0;overflow:visible}}"
        f".cf-{uid} span{{position:absolute;top:-10px;width:8px;height:12px;border-radius:2px;opacity:0;"
        f"animation-name:cf-fall-{uid};animation-timing-function:ease-in}}"
        f"@keyframes cf-fall-{uid}{{0%{{transform:translateY(0) rotate(0);opacity:1}}"
        f"100%{{transform:translateY(140px) rotate(540deg);opacity:0}}}}</style>"
        f'<div class="cf-{uid}">{pieces}</div>'
        f'<div style="font-family:{FONT};margin-top:10px;padding:10px 14px;border-radius:8px;'
        f'background:#eef8f1;color:{INK};border:1px solid #b9e2c6">'
        f"🎉 <b>{html.escape(sheet)} complete</b>: every automatic check of this sheet passes. "
        f"A bonus challenge is unlocked: run <code>bonus()</code>."
        f"</div>"
    )


def small_pie(passed: int, total: int) -> str:
    """A small ring with the count beside it, for the progress table."""
    return (
        '<span style="display:inline-flex;align-items:center;gap:6px">'
        f"{pie(passed, total, size=22, label=False)}<span>{passed}/{total}</span></span>"
    )


def progress_table(sheet, rows, uid) -> str:
    """rows: (task, status) with status None (not checked) or (passed, total)."""
    esc = html.escape
    body = []
    for task, status in rows:
        stars = "★" * task.stars + "☆" * (3 - task.stars)
        kind = {"code": "Code", "think": "Think", "explore": "Explore"}[task.kind]
        if task.checkable:
            cell = small_pie(*status) if status else '<span style="color:#9aa3ad">not checked yet</span>'
        else:
            cell = '<span style="color:#9aa3ad">—</span>'
        body.append(
            f'<tr><td style="padding:2px 10px 2px 0"><b>{esc(task.id)}</b></td>'
            f'<td style="padding:2px 10px">{kind}</td><td style="padding:2px 10px;color:#c58a19">{stars}</td>'
            f'<td style="padding:2px 10px;color:{MUTED}">~{task.minutes} min</td>'
            f'<td style="padding:2px 10px" data-task="{esc(task.id)}">{cell}</td></tr>'
        )
    return (
        f'<div id="pg-{uid}" style="font-family:{FONT};color:{INK}">'
        f'<div style="margin-bottom:6px"><b>{esc(sheet)}</b> · progress</div>'
        f'<table style="border-collapse:collapse;font-size:92%">{"".join(body)}</table></div>'
    )
