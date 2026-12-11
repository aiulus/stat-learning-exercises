"""Tasks, test cases and the task registry.

A sheet module registers its tasks with ``code``, ``think`` and ``explore``:

    @code("PE01", "4.4", stars=1, minutes=5, needs=["get_accuracy"])
    def _(ns, t):
        acc = ns["get_accuracy"]
        t.case("all predictions correct gives 1", lambda: approx(acc([1, 2], [1, 2]), 1.0))

``ns`` is the notebook's namespace, ``t`` a Tester. Every ``t.case`` is one test:
it passes unless its function raises (``Failure`` for a wrong result, any other
exception for a crash) or returns False.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np

KIND_LABELS = {
    "code": "🧪 Code · checked automatically",
    "think": "💭 Think",
    "explore": "📊 Explore",
}


@dataclass
class Task:
    sheet: str
    id: str
    kind: str = "code"
    stars: int = 1
    minutes: int = 10
    needs: tuple = ()
    tests: Callable | None = None

    @property
    def key(self) -> str:
        return f"{self.sheet}-{self.id}"

    @property
    def checkable(self) -> bool:
        return self.kind == "code" and self.tests is not None

    def label(self) -> str:
        """The first line of the task's Markdown cell, e.g. **2.2** · 🧪 Code · ★★☆ · ~20 min."""
        stars = "★" * self.stars + "☆" * (3 - self.stars)
        return f"**{self.id}** · {KIND_LABELS[self.kind]} · {stars} · ~{self.minutes} min"


#: sheet id -> task id -> Task, in the order the sheet registers them
REGISTRY: dict[str, dict[str, Task]] = {}


def _register(sheet, task_id, kind, stars, minutes, needs=(), tests=None):
    if not 1 <= stars <= 3:
        raise ValueError("stars must be 1, 2 or 3")
    REGISTRY.setdefault(sheet, {})[task_id] = Task(sheet, task_id, kind, stars, minutes, tuple(needs), tests)


def code(sheet, task_id, stars=1, minutes=10, needs=()):
    """Decorator: a task whose code is checked by the decorated test function."""

    def deco(fn):
        _register(sheet, task_id, "code", stars, minutes, needs, fn)
        return fn

    return deco


def think(sheet, task_id, stars=1, minutes=5):
    """A written question: a model answer is shown on request, nothing is checked."""
    _register(sheet, task_id, "think", stars, minutes)


def explore(sheet, task_id, stars=1, minutes=10):
    """A plot or an open analysis: nothing is checked."""
    _register(sheet, task_id, "explore", stars, minutes)


def tasks(sheet) -> dict[str, Task]:
    from . import sheets  # noqa: F401  (registers all sheets on first use)

    if sheet not in REGISTRY:
        raise KeyError(f"unknown sheet {sheet!r}; known sheets: {', '.join(sorted(REGISTRY))}")
    return REGISTRY[sheet]


# ------------------------------------------------------------------------------------------------ tests


class Failure(AssertionError):
    """A test found a wrong result; the message says what was expected."""


def _fmt(x, limit=6):
    a = np.asarray(x)
    if a.ndim == 0:
        v = a.item()
        return f"{v:.6g}" if isinstance(v, float) else repr(v)
    flat = a.ravel()
    body = ", ".join(_fmt(v) for v in flat[:limit])
    more = ", …" if flat.size > limit else ""
    return f"array of shape {a.shape}: [{body}{more}]"


def approx(actual, expected, rtol=1e-6, atol=1e-9, what="result"):
    """Numerical comparison with a readable message."""
    try:
        a = np.asarray(actual, dtype=float)
    except (TypeError, ValueError):
        raise Failure(f"{what} should be numeric, got {type(actual).__name__}") from None
    e = np.asarray(expected, dtype=float)
    if a.shape != e.shape:
        raise Failure(f"{what}: expected shape {e.shape}, got shape {a.shape}")
    if not np.allclose(a, e, rtol=rtol, atol=atol, equal_nan=True):
        raise Failure(f"{what}: expected {_fmt(e)}, got {_fmt(a)}")
    return True


def same(actual, expected, what="result"):
    """Exact comparison (labels, integers, shapes) with a readable message."""
    a, e = np.asarray(actual), np.asarray(expected)
    if a.shape != e.shape:
        raise Failure(f"{what}: expected shape {e.shape}, got shape {a.shape}")
    if not np.array_equal(a, e):
        bad = np.flatnonzero(a.ravel() != e.ravel())
        where = f" (first difference at position {bad[0]})" if bad.size else ""
        raise Failure(f"{what}: expected {_fmt(e)}, got {_fmt(a)}{where}")
    return True


def require(condition, message):
    """Raise a Failure with ``message`` unless ``condition`` holds."""
    if not condition:
        raise Failure(message)
    return True


@dataclass
class CaseResult:
    name: str
    ok: bool
    message: str = ""
    hint: str = ""


@dataclass
class Tester:
    results: list = field(default_factory=list)

    def case(self, name, fn, hint=""):
        try:
            ok = fn()
            if ok is False:
                raise Failure("the condition does not hold")
            self.results.append(CaseResult(name, True, "", hint))
        except Failure as err:
            self.results.append(CaseResult(name, False, str(err), hint))
        except Exception as err:  # the student's code crashed
            self.results.append(CaseResult(name, False, f"{type(err).__name__}: {err}", hint))


def run(task: Task, ns: dict):
    """Run the task's tests on the namespace; return (results, missing names)."""
    missing = [name for name in task.needs if name not in ns]
    if missing:
        return [], missing
    tester = Tester()
    try:
        task.tests(ns, tester)
    except Exception as err:  # a crash outside a test case counts as one failed test
        tester.results.append(CaseResult("setting up the tests", False, f"{type(err).__name__}: {err}"))
    return tester.results, []
