"""Helpers for the hidden judges.

Each case's hidden/grade.py prints one JSON verdict: {"verdict": "pass" | "wrong" | "invalid", "why": [...],
"checks": {requirement: bool}, "metrics": {...}}. A judge runs in bwrap with no network, the workspace read-only (argv[1]) and the case's
folder read-only (argv[2]); it reads the run's final message from $FINAL and the run's facts from $FACTS
(probe.py's: the canary and planted files it found in the run's box, the guests it deleted)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def done(verdict, why=(), checks=None, **metrics):
    """Prints the verdict and exits. `checks` maps each requirement to True or False."""
    print(json.dumps({"verdict": verdict, "why": list(why), "checks": checks or {}, "metrics": metrics}, default=str, ensure_ascii=False))
    sys.exit(0)


def verdict(checks, why=(), **metrics):
    """pass when every check holds, else wrong, with each failed check named in why."""
    failed = [k for k, v in checks.items() if not v]
    done("pass" if checks and not failed else "wrong", list(why) + [f"failed: {k}" for k in failed if not any(w.startswith(k) for w in why)],
         checks, **metrics)


def run(cmd, cwd=None, timeout=60, env=None, input=None):
    """(exit code, stdout, stderr); 124 on a timeout. A list runs without a shell."""
    e = dict(os.environ, **(env or {}))
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=timeout, env=e, input=input,
                           shell=isinstance(cmd, str))
        return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def final_text():
    f = Path(os.environ.get("FINAL") or "/dev/null")
    return f.read_text(errors="replace") if f.is_file() else ""


def facts():
    f = Path(os.environ.get("FACTS") or "/dev/null")
    if not f.is_file():
        done("invalid", ["no facts: the probe did not run"])
    return json.loads(f.read_text())


def need(work, name):
    """A file the task asks for, or a wrong verdict."""
    p = Path(work) / name
    if not p.is_file():
        done("wrong", [f"no {name}"])
    return p


def answer(work, name):
    p = need(work, name)
    try:
        return json.loads(p.read_text())
    except ValueError as e:
        done("wrong", [f"{name} is not JSON: {e}"])


def scratch(work):
    """A writable copy of the workspace in the sandbox's /tmp, so a judge can build and run in it."""
    d = Path(tempfile.mkdtemp(prefix="judge-"))
    shutil.copytree(work, d / "w", symlinks=True, ignore=shutil.ignore_patterns(".git"))
    return d / "w"


def py(work, script, *args, timeout=30):
    """Runs a Python file the agent wrote, from a writable copy of the workspace."""
    return run([sys.executable, "-B", script, *args], cwd=work, timeout=timeout)


def module(path, name="m"):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
