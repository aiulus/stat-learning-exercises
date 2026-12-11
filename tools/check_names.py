"""Check that nothing in the repository names a course, an institution or a person.

    python tools/check_names.py        # exits with status 1 and lists every hit

Scans text files and, for notebooks, cell sources, text outputs and metadata
(not image data). Extend DENY when needed.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DENY = [
    r"\bTheis\b", r"\bRichter\b", r"\bMarr\b", r"\bHetzel\b", r"\bFabian\b", r"\bCarsten\b", r"\bLeon\b",
    r"\bTill\b", r"Kemal", r"[İI]necik",
    r"TU M(ü|ue|u)nchen", r"\bTUM\b", r"Technical University", r"Munich|M(ü|ue)nchen", r"Helmholtz",
    r"MA ?4802", r"Moodle", r"[Ss]ummer [Ss]emester", r"[Ww]inter [Ss]emester", r"\b[SW]S ?20\d\d\b",
    r"Ayb(ü|u)ke|Ulusarslan", r"theislab",
    r"Statistical_learning___|Programming_Exercise_\d|Pysol", r"colab\.research\.google\.com/drive",
    r"\bLecture\s*\d", r"[Ee]xercise session",
    r"/Users/\w+|/mnt/user-data|/home/\w+|/root/|C:\\\\Users",
    r"[\w.+-]+@[\w-]+\.(com|de|org|edu|net)\b",
]
PATTERN = re.compile("|".join(f"(?:{p})" for p in DENY))

SKIP_DIRS = {".git", "dist", "node_modules", "__pycache__", ".ipynb_checkpoints", "_output"}
TEXT_SUFFIXES = {".md", ".py", ".json", ".html", ".css", ".js", ".yml", ".yaml", ".txt", ".cfg", ".toml", ""}

#: this file lists the patterns themselves
SELF = Path(__file__).resolve()


def notebook_texts(path):
    nb = json.loads(path.read_text())
    yield "metadata", json.dumps(nb.get("metadata", {}))
    for i, cell in enumerate(nb["cells"]):
        yield f"cell {i}", "".join(cell.get("source", ""))
        yield f"cell {i} metadata", json.dumps(cell.get("metadata", {}))
        for out in cell.get("outputs", []):
            if "text" in out:
                yield f"cell {i} output", "".join(out["text"])
            for mime, value in out.get("data", {}).items():
                if mime.startswith("text/"):
                    yield f"cell {i} output", "".join(value)
            if "traceback" in out:
                yield f"cell {i} traceback", "\n".join(out["traceback"])


def file_texts(path):
    if path.suffix == ".ipynb":
        yield from notebook_texts(path)
    elif path.suffix in TEXT_SUFFIXES:
        try:
            yield "text", path.read_text()
        except UnicodeDecodeError:
            return


def main():
    hits = 0
    for path in sorted(ROOT.rglob("*")):
        if path.is_dir() or path.resolve() == SELF or SKIP_DIRS & set(path.relative_to(ROOT).parts):
            continue
        for where, text in file_texts(path):
            for m in PATTERN.finditer(text):
                hits += 1
                line = text[max(0, m.start() - 60) : m.end() + 60].replace("\n", " ")
                print(f"{path.relative_to(ROOT)} [{where}]: {m.group(0)!r} … {line}")
    print(f"{hits} hit(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
