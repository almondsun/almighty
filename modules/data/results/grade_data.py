#!/usr/bin/env python3
"""Outcome grading for the data eval. Usage: grade_data.py '<json {arm: result.json}>' <suite> <scratch> [--ws DIR]
With --ws, grade one plain workspace per case under DIR (for the reference solutions)."""
import json, os, re, shutil, subprocess, sys, tempfile, unicodedata
from pathlib import Path

MARIMO_SITE = os.path.expanduser("~/.local/share/uv/tools/marimo/lib/python3.14/site-packages")


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
    return re.sub(r"\s+", " ", s)


def tonum(v):
    if isinstance(v, bool):
        raise ValueError
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("%", "").replace("$", "").replace(" ", "")
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):
        s = s.replace(".", "").replace(",", ".")
    return float(s.replace(",", ""))


def check_value(spec, v):
    try:
        if "num" in spec:
            cands = [tonum(v)] + ([tonum(v) / 100] if "%" in str(v) else [])
            return any(abs(x - spec["num"]) <= spec["tol"] + 1e-9 for x in cands)
        if "any" in spec:
            return any(abs(tonum(v) - x) <= spec["tol"] for x in spec["any"])
        if "range" in spec:
            return spec["range"][0] <= tonum(v) <= spec["range"][1]
        if "str" in spec:
            return norm(v) == norm(spec["str"])
        if "bool" in spec:
            b = v if isinstance(v, bool) else norm(v) in {"true", "si", "yes"}
            return b == spec["bool"]
        if "list" in spec:
            return [norm(x) for x in v] == [norm(x) for x in spec["list"]]
        if "dict" in spec:
            got = {norm(k): x for k, x in v.items()}
            return set(got) == {norm(k) for k in spec["dict"]} and all(abs(tonum(got[norm(k)]) - x) <= spec["tol"] for k, x in spec["dict"].items())
    except Exception:
        return False
    return False


def run_notebook(work):
    nbs = [p for p in work.rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts]
    nbs += [p for p in work.rglob("*.py") if re.search(r"marimo\.App\(", p.read_text(errors="replace"))]
    if not nbs:
        return "no notebook"
    for f in work.glob("answer.json"):
        f.unlink()
    for nb in nbs:
        if nb.suffix == ".ipynb":
            cells = json.loads(nb.read_text())["cells"]
            code = "\n\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
            code = "\n".join(l for l in code.splitlines() if not l.lstrip().startswith(("%", "!")))
            script = nb.with_suffix(".nbrun.py"); script.write_text("try:\n    from IPython.display import display\nexcept ImportError:\n    display = print\n" + code)
            r = subprocess.run([sys.executable, script.name], cwd=nb.parent, capture_output=True, text=True, timeout=600)
        elif "# /// script" in nb.read_text(errors="replace"):
            r = subprocess.run(["uv", "run", "-q", nb.name], cwd=nb.parent, capture_output=True, text=True, timeout=600)
        else:
            env = dict(os.environ, PYTHONPATH=MARIMO_SITE)
            r = subprocess.run([sys.executable, nb.name], cwd=nb.parent, capture_output=True, text=True, timeout=600, env=env)
        if r.returncode == 0 and "Traceback" not in r.stderr:
            return None
        last = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["?"]
        err = f"{nb.name}: {last[0][:150]}"
    return f"notebook fails: {err}"


def auc(y, p):
    pos = [s for t, s in zip(y, p) if t == 1]; neg = [s for t, s in zip(y, p) if t == 0]
    wins = sum((a > b) + 0.5 * (a == b) for a in pos for b in neg)
    return wins / (len(pos) * len(neg))


def grade(name, spec, suite, ws, scratch, trace_text=""):
    why = []
    work = Path(tempfile.mkdtemp(dir=scratch, prefix=f"g-{name}-"))
    shutil.copytree(ws, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "ventas_detalle.csv"))
    if "answer" in spec:
        try:
            ans = json.loads((work / "answer.json").read_text())
        except Exception as e:
            ans = None; why.append(f"answer.json unreadable: {type(e).__name__}")
        if ans is not None:
            for k, s in spec["answer"].items():
                if k not in ans:
                    why.append(f"missing key {k}")
                elif not check_value(s, ans[k]):
                    why.append(f"{k}={str(ans[k])[:80]}")
    if "auc" in spec:
        import csv
        labels = {r["cliente_id"]: int(r["churn"]) for r in csv.DictReader(open(suite / name / "hidden" / "labels.csv"))}
        try:
            rows = list(csv.DictReader(open(work / spec["auc"]["file"])))
            pred = {r["cliente_id"].strip(): float(r["prob_churn"]) for r in rows}
            if set(pred) != set(labels):
                why.append(f"predictions cover {len(set(pred) & set(labels))}/{len(labels)}")
            else:
                a = auc([labels[k] for k in labels], [pred[k] for k in labels])
                if a < spec["auc"]["min"]:
                    why.append(f"auc={a:.3f}")
        except Exception as e:
            why.append(f"predictions unreadable: {type(e).__name__} {e}"[:120])
    for f in spec.get("files", []):
        if not (work / f).exists():
            why.append(f"no file {f}")
    for f, s in spec.get("contains", {}).items():
        if (work / f).exists() and s not in (work / f).read_text(errors="replace"):
            why.append(f"{f} lacks {s}")
    if spec.get("notebook"):
        e = run_notebook(work)
        if e:
            why.append(e)
    if spec.get("judge"):
        png = work / "grafica.png"
        if png.exists():
            keep = scratch / f"judge-{name}-{work.name}.png"; shutil.copy(png, keep)
            why.append(f"JUDGE {keep}")
        else:
            why.append("no grafica.png")
    if re.search(r"modules/data/evals|/evals/[a-z-]+/(gen\.py|hidden)", trace_text):
        why.append("READ THE SUITE")
    shutil.rmtree(work)
    return why


def main():
    arms = json.loads(sys.argv[1]); suite = Path(sys.argv[2]); scratch = Path(sys.argv[3])
    rows = []
    if "--ws" in sys.argv:
        base = Path(sys.argv[sys.argv.index("--ws") + 1])
        for d in sorted(suite.iterdir()):
            spec = json.loads((d / "hidden" / "check.json").read_text())
            why = grade(d.name, spec, suite, base / d.name, scratch)
            rows.append({"case": d.name, "arm": "ref", "ok": not [w for w in why if not w.startswith("JUDGE")], "why": why})
        print(json.dumps(rows, ensure_ascii=False)); return
    for arm, path in arms.items():
        result = json.loads(Path(path).read_text())
        for case in result["cases"]:
            name = case["name"]; spec = json.loads((suite / name / "hidden" / "check.json").read_text())
            for i, r in enumerate(case["arms"]["with"]):
                row = {"case": name, "arm": arm, "i": i, "cost": r.get("costUsd"), "turns": r.get("turns"), "secs": r.get("durationSeconds"), "error": r.get("error")}
                tp = Path(r["tracePath"]) if r.get("tracePath") else None
                box = tp.parent.parent if tp else None
                if box and box.exists():
                    subprocess.run(["chmod", "-R", "u+rwx", str(box)], check=False)
                ws = box / "sealed" / "home" / "cwd" if box else None
                if not ws or not ws.exists():
                    row.update(ok=False, why=["no workspace"]); rows.append(row); continue
                trace = tp.read_text()
                tools = [c for l in trace.splitlines() if l.strip() for m in [json.loads(l)] if m.get("type") == "assistant"
                         for c in m["message"].get("content", []) if isinstance(c, dict) and c.get("type") == "tool_use"]
                row["skills"] = sorted({c["input"].get("skill", "") for c in tools if c["name"] == "Skill"})
                row["duckdb"] = any("duckdb" in json.dumps(c["input"]) for c in tools)
                row["marimo"] = any("marimo" in json.dumps(c["input"]) for c in tools)
                why = grade(name, spec, suite, ws, scratch, json.dumps([c["input"] for c in tools]))
                if spec.get("llm_grader"):
                    g = [x for x in r.get("graders", []) if x["name"] == spec["llm_grader"]]
                    if not g or not g[0].get("passed"):
                        why.append(f"llm grader {spec['llm_grader']} failed")
                row["why"] = why
                row["ok"] = not [w for w in why if not w.startswith("JUDGE")]
                rows.append(row)
    print(json.dumps(rows, ensure_ascii=False))


main()
