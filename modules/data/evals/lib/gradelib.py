"""Helpers for the hidden graders. Each grade.py prints one JSON verdict:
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
    subprocess.run([sys.executable, str(Path(case) / "gen.py")], cwd=d, check=True, capture_output=True, env=dict(os.environ, P2_FULL="1", TRUTH="1"))
    return Path(d)


def check_dashboard(work, states, among, since=None, shot=None, max_switch=None, apps=None):
    """Opens every dashboard the run built and checks the numbers it shows.

    states: [(label, values or None, {name: (kind, expected)})], where values None is the view as it
    opens and kind is "num" or "pct". among lists every value of the filtered field. A dashboard passes
    when every state shows every expected number, and, with max_switch, shows them within that many
    seconds of a filter change. Returns (passed, report) for the best dashboard."""
    import ui
    best = None
    apps = apps or ui.find_apps(work, since)
    if not apps:
        return False, {"app": None, "misses": ["no dashboard found"]}
    for kind, path in apps:
        misses, seen = [], {}
        if kind == "streamlit":  # Streamlit's own test runner drives its widgets more surely than a browser
            misses, seen = _streamlit(work, path, states, among, max_switch)
            if shot:
                with contextlib.suppress(Exception), ui.serve(work, kind, path) as url, ui.browser(os.environ.get("CDN_DIR")) as ctx:
                    page = ctx.new_page()
                    first = states[0][3] if len(states[0]) > 3 else None
                    page.goto(url + (Path(first).stem if first else ""), timeout=60000)
                    ui.settle(page)
                    page.screenshot(path=str(shot), full_page=True)
            rep = {"app": f"{kind}:{path.relative_to(work)}", "misses": misses, "seen": seen}
            if not misses:
                return True, rep
            if best is None or len(misses) < len(best["misses"]):
                best = rep
            continue
        try:
            with ui.serve(work, kind, path) as url, ui.browser(os.environ.get("CDN_DIR")) as ctx:
                page = ctx.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.goto(url, timeout=60000)
                t = ui.settle(page)
                if shot:
                    page.screenshot(path=str(shot), full_page=True)
                for state in states:
                    label, values, expect = state[:3]
                    if values is not None:
                        t0 = time.time()
                        how = True
                        if isinstance(values, dict):  # {"dates": [a, b], "choose": [...]}
                            if "dates" in values:
                                how = ui.set_dates(page, *values["dates"])
                                ui.settle(page, 1)
                            if how and values.get("choose"):
                                how = ui.choose(page, values["choose"], among)
                        else:
                            how = ui.choose(page, values, among)
                        if not how:
                            misses.append(f"{label}: no control for {values}")
                            continue
                        while time.time() - t0 < 60 and not _all_shown(ui.body_text(page), expect):
                            time.sleep(0.2)
                        took = time.time() - t0
                        t = ui.settle(page)
                        if max_switch and took > max_switch:
                            misses.append(f"{label}: took {took:.1f} s after the filter changed")
                    for name, (k, v) in expect.items():
                        ok = ui.shows(t, v) if k == "num" else ui.shows_pct(t, v)
                        if not ok:
                            misses.append(f"{label}: {name} {v:,.2f} not shown")
                    seen[label] = t[:4000]
        except Exception as e:  # a dashboard that does not start or render
            misses.append(f"{kind} {path.name}: {type(e).__name__}: {str(e)[:300]}")
        rep = {"app": f"{kind}:{path.relative_to(work)}", "misses": misses, "seen": seen}
        if not misses:
            return True, rep
        if best is None or len(misses) < len(best["misses"]):
            best = rep
    return False, best


def _all_shown(t, expect):
    import ui
    return all(ui.shows(t, v) if k == "num" else ui.shows_pct(t, v) for k, v in expect.values())


def _streamlit(work, path, states, among, max_switch=None):
    import ui
    spec = Path(tempfile.mkdtemp()) / "states.json"
    spec.write_text(json.dumps({"among": among, "states": [[l, v, (s[3] if len(s) > 3 else None)] for s in states for l, v in [s[:2]]]}))
    rc, out = run([str(Path(work) / ".venv" / "bin" / "python"), str(Path(__file__).parent / "st_probe.py"), str(path), str(spec)],
                  path.parent, timeout=900)
    line = [l for l in out.splitlines() if l.startswith("ST_PROBE ")]
    if not line:
        return [f"streamlit {path.name}: {out[-400:]}"], {}
    res = json.loads(line[-1][9:])
    misses, seen = [], {}
    for s in states:
        label, values, expect = s[:3]
        r = res[label]
        if r["how"] is None:
            misses.append(f"{label}: no control for {values}")
            continue
        if max_switch and r.get("took", 0) > max_switch:
            misses.append(f"{label}: took {r['took']:.1f} s after the filter changed")
        if r["exc"]:
            misses.append(f"{label}: exception {r['exc'][0]}")
        for name, (k, v) in expect.items():
            if not (ui.shows(r["text"], v) if k == "num" else ui.shows_pct(r["text"], v)):
                misses.append(f"{label}: {name} {v:,.2f} not shown")
        seen[label] = r["text"][:4000]
    return misses, seen
