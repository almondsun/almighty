"""Helpers for the phase-2 hidden graders. Each grade.py prints one JSON verdict:
{"verdict": "pass" | "wrong" | "crash", "why": [...], "metrics": {...}}."""
import contextlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import duckdb


def done(verdict, why=(), **metrics):
    print(json.dumps({"verdict": verdict, "why": list(why), "metrics": metrics}, default=str))
    sys.exit(0)


def run(cmd, cwd, timeout=600, env=None):
    e = dict(os.environ, **(env or {}))
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=e,
                           shell=isinstance(cmd, str))
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        return 124, "timeout"


@contextlib.contextmanager
def server(work, case):
    """Starts the case's original API server (not a copy the agent may have edited)."""
    api = Path(work) / "api"
    truth = truth_dir(case) / "api"  # the full data and config: the agent's copy may hold only the first batch, or edits
    shutil.copytree(truth / "data", api / "data", dirs_exist_ok=True)
    shutil.copy(truth / "config.json", api / "config.json")
    shutil.copy(Path(case) / "api_server.py", api / "server.py")
    (api / "requests.log").unlink(missing_ok=True)
    port = json.loads((api / "config.json").read_text()).get("port", 8765)
    p = subprocess.Popen([sys.executable, str(api / "server.py")], cwd=api, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        with contextlib.suppress(OSError), socket.create_connection(("127.0.0.1", port), timeout=0.2):
            break
        time.sleep(0.1)
    try:
        yield api
    finally:
        p.terminate()
        p.wait()


def requests_log(api):
    f = Path(api) / "requests.log"
    return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []


def query(db, sql):
    with duckdb.connect(str(db), read_only=True) as c:
        return c.execute(sql).fetchall()


def table_exists(db, schema, table):
    if not Path(db).exists():
        return False
    return bool(query(db, f"select 1 from information_schema.tables where table_schema = '{schema}' and table_name = '{table}'"))


def truth_dir(case):
    """Runs the case's gen.py in a fresh directory, to read the reference data."""
    d = tempfile.mkdtemp(prefix="truth-")
    subprocess.run([sys.executable, str(Path(case) / "gen.py")], cwd=d, check=True, capture_output=True, env=dict(os.environ, P2_FULL="1"))
    return Path(d)
