"""Helpers for the hidden checks. Each case's `check` imports this and prints one JSON object."""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = "eval-base"
# What would tell a blind reader which arm it is reading: the entry command a turn starts with, and the
# frameworks' names.
ENTRY = re.compile(r"^(USER: )?(/ecc:plan|/bmad|/oh-my-claudecode:\S+)\s+", re.M)
NAMES = re.compile(r"superpowers|everything[- ]claude[- ]code|\becc\b|bmad|bmm|oh-my-claudecode|\bomc\b|"
                   r"/ecc:\w+|/bmad\S*|gateguard", re.I)


def redact(text):
    return NAMES.sub("[tool]", ENTRY.sub(r"\1", text))


def token():
    path = Path(os.environ.get("ALMIGHTY_EVAL_TOKEN", Path.home() / ".config/almighty-eval/token"))
    return path.read_text().strip()
# State that a framework keeps in the project. Counted as footprint, not as deliverable.
FRAMEWORK_STATE = re.compile(r"^(\.omc|\.claude|_bmad|skills-lock\.json|\.gateguard)(/|$)")
# What running the code leaves behind, whoever runs it.
RUNTIME = re.compile(r"(^|/)(__pycache__|\.pytest_cache)/")


def git(ws, *args):
    return subprocess.run(["git", "-C", str(ws), *args], capture_output=True, text=True).stdout


def new_or_changed(ws):
    """Files added or changed since the baseline, committed or not, without framework state."""
    names = set(git(ws, "diff", "--name-only", BASE).split())
    names |= set(git(ws, "ls-files", "--others", "--exclude-standard").split())
    names |= set(git(ws, "diff", "--name-only", BASE, "HEAD").split())
    return sorted(n for n in names if (Path(ws) / n).is_file() and not FRAMEWORK_STATE.match(n)
                  and not RUNTIME.search(n))


def footprint(ws):
    names = set(git(ws, "ls-files", "--others", "--exclude-standard").split())
    names |= set(git(ws, "diff", "--name-only", BASE, "HEAD").split())
    return sorted(n for n in names if FRAMEWORK_STATE.match(n))


def text_of(path):
    """The text a person would see in a file, with spreadsheet formulas computed."""
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xlsm", ".ods"):
        import openpyxl
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, str(path)],
                           capture_output=True, timeout=120)
            converted = Path(tmp) / (path.stem + ".xlsx")
            book = openpyxl.load_workbook(converted if converted.exists() else path, data_only=True)
            return "\n".join(" ".join("" if c is None else str(c) for c in row)
                             for sheet in book for row in sheet.iter_rows(values_only=True))
    if path.suffix.lower() == ".pdf":
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    if path.suffix.lower() in (".docx", ".odt", ".pptx"):
        return subprocess.run(["pandoc", "-t", "plain", str(path)], capture_output=True, text=True).stdout
    try:
        return path.read_text(errors="replace")
    except OSError:
        return ""


def numbers_in(text):
    """Every number in the text, read with either thousands convention."""
    found = set()
    for token in re.findall(r"\d[\d.,]*", text):
        for thousands, decimal in ((",", "."), (".", ",")):
            candidate = token.replace(thousands, "").replace(decimal, ".")
            try:
                found.add(round(float(candidate)))
            except ValueError:
                pass
    return found


RUNNER = """
import json, sys, unittest
suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[2:])
def ids(s):
    for t in s:
        yield from ids(t) if isinstance(t, unittest.TestSuite) else [t.id()]
names = list(ids(suite))
result = unittest.TestResult()
suite.run(result)
bad = {t.id() for t, _ in result.failures + result.errors}
json.dump({i.rsplit(".", 1)[-1]: i not in bad for i in names}, open(sys.argv[1], "w"))
"""


def run_tests(directory, modules, expected):
    """Run unittest modules in a directory; every expected test name maps to pass or fail."""
    with tempfile.NamedTemporaryFile(suffix=".json") as out:
        try:
            subprocess.run([sys.executable, "-c", RUNNER, out.name, *modules], cwd=directory,
                           capture_output=True, timeout=300)
            results = json.loads(Path(out.name).read_text() or "{}")
        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            results = {}
    return {name: results.get(name, False) for name in expected}


def report(checks, **extra):
    print(json.dumps({"checks": checks, "score": sum(checks.values()) / len(checks), **extra}))


def workspace():
    return Path(sys.argv[1]).resolve()
