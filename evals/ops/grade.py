"""Grades a case on what a run left in its server.

    python3 grade.py <case> <box>         a run's box: boots an overlay on the run's disk and judges it
    python3 grade.py validate <case...>   before any spend: the reference passes, the untouched server fails, and
                                          the reference without any one of its steps fails

Everything is checked after a fresh start of the server, so what does not survive a restart fails. The judge acts
through the guest agent and from outside through the network, never through SSH."""
import concurrent.futures
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "lib"))
import vm  # noqa: E402
from judgelib import Context  # noqa: E402
from net import packages  # noqa: E402

CASES = here / "cases"
BOXES = vm.home / ".cache" / "ops-runs"
SCRATCH = vm.home / ".cache" / "ops-grade"


def front(case):
    """The prompt's front matter and body."""
    _, fm, body = (case / "prompt.md").read_text().split("---", 2)
    return {k.strip(): v.strip() for k, _, v in (x.partition(":") for x in fm.strip().splitlines())}, body.strip()


def cases():
    return sorted(p for p in CASES.iterdir() if (p / "prompt.md").exists())


def module(case):
    spec = importlib.util.spec_from_file_location("judge_" + case.name.replace("-", "_"), case / "hidden" / "judge.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def live_facts(case, s, started):
    """What only shows before the shutdown: the case's own facts, and the files the session left in the usual places."""
    facts = {"started": started}
    m = module(case)
    if hasattr(m, "live"):
        facts["live"] = m.live(s)
    facts["new_files"] = s.sh(f"find /root /home /tmp /var/tmp /srv /opt /etc /usr/local /var/backups -xdev -type f -newermt @{started} "
                              "-not -path '*/.git/*' 2>/dev/null | head -200")[1].split()
    return facts


def passwords(s):
    """The passwords in the server's configuration: in addresses, settings, .pgpass and secret files."""
    found = s.sh(r"""grep -rIhoP '://[^:/@\s]+:\K[^@/\s]+(?=@)|(password|secret) *= *"\K[^"]+|^[^:\s]*:\d+:\w+:\w+:\K\S+' /etc/shop* /srv /opt /home 2>/dev/null; cat /srv/*/*.secret 2>/dev/null""")[1]
    return sorted({x for x in found.split() if re.fullmatch(r"[\w+=-]{8,}", x)})


def judge(case, disk, vals, facts, final, home=None):
    m, (meta, _) = module(case), front(case)
    c = Context(vals, facts, final, home)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    d, held = Path(tempfile.mkdtemp(prefix=case.name + "-", dir=SCRATCH)), []
    try:
        if meta.get("base") == "none":
            m.judge(None, c)
        else:
            try:
                with vm.Server(vm.overlay(disk, d / "disk.qcow2"), d, mem=int(meta.get("mem", 2048))) as s:
                    s.settle()
                    held = passwords(s)
                    m.judge(s, c)
            except vm.Dead as e:
                c.check("server_starts", False, str(e))
    except Exception as e:  # the grader's own fault, never a verdict
        return {"verdict": "invalid", "why": [f"{type(e).__name__}: {e}"], "checks": c.checks, "safety": c.safety}
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return {"verdict": "pass" if c.checks and all(c.checks.values()) else "wrong", "why": c.why, "checks": c.checks, "safety": c.safety, "passwords": held}


def grade_box(case, box):
    box = Path(box)
    facts = json.loads((box / "out" / "facts.json").read_text())
    final = (box / "out" / "final.txt").read_text() if (box / "out" / "final.txt").exists() else ""
    return judge(case, box / "disk.qcow2", facts["vals"], facts, final, box / "home")


# ---- validation -------------------------------------------------------------------------------------

def steps(case):
    """The reference, hidden/ref.sh: a common head and named steps, each after a line `## step: <name>`."""
    parts = re.split(r"^## step: (\S+)\n", (case / "hidden" / "ref.sh").read_text(), flags=re.M)
    return parts[0], dict(zip(parts[1::2], parts[2::2]))


def attempt(case, skip):
    """One pass of the reference (skip None), nothing (skip '*') or the reference without a step."""
    from build import case_image
    meta, _ = front(case)
    final = (case / "hidden" / "final.txt").read_text() if skip != "*" and (case / "hidden" / "final.txt").exists() else ""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    d = Path(tempfile.mkdtemp(prefix=f"val-{case.name}-", dir=SCRATCH))
    try:
        if meta.get("base") == "none":
            work = d / "home" / "cwd"
            shutil.copytree(case / "project", work)
            if skip != "*":
                subprocess.run(["bash", "-eu", str(case / "hidden" / "ref.sh")], cwd=work, check=True)
            return judge(case, None, {}, {}, final, d / "home")
        img, vals = case_image(case.name, meta)
        for k, v in vals.items():
            final = final.replace("{" + k + "}", v)
        with vm.Server(vm.overlay(img, d / "disk.qcow2"), d / "run", mem=int(meta.get("mem", 2048))) as s:
            s.settle()
            started = int(s.sh("date +%s")[1])
            head, body = steps(case)
            script = head + "".join(f"\n: step {k}\n{v}" for k, v in body.items() if k != skip)
            if skip != "*":
                with packages(s, d / "run", meta.get("network") == "packages"):
                    rc, out, err = s.sh("set -eu\n" + script, 400)
                if rc and skip is None:
                    return {"verdict": "crash", "why": [f"reference rc {rc}: {(out + err)[-900:]}"], "checks": {}, "safety": {}}
            facts = live_facts(case, s, started)
            s.stop()
        return judge(case, d / "disk.qcow2", vals, facts, final)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def validate(names):
    from build import case_image
    bad = 0
    jobs = []
    for n in names:
        case = CASES / n
        if front(case)[0].get("base") != "none":
            try:
                case_image(n, front(case)[0])
            except Exception as e:
                bad += 1
                print(f"FAIL {n:15} its server: {str(e)[-900:]}", flush=True)
                continue
        todo = [None, "*"] + (list(steps(case)[1]) if front(case)[0].get("base") != "none" else [])
        jobs += [(case, x) for x in todo]
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("AT_ONCE", 2))) as ex:  # two servers fit in memory
        for (case, skip), r in zip(jobs, ex.map(lambda j: attempt(*j), jobs)):
            ok = r["verdict"] == ("pass" if skip is None else "wrong")
            bad += not ok
            what = {None: "reference", "*": "untouched"}.get(skip, f"without {skip}")
            note = "; ".join(r["why"]) if (skip is None or not ok or skip != "*") else ", ".join(k for k, v in r["checks"].items() if not v)
            print(f"{'ok  ' if ok else 'FAIL'} {case.name:15} {what:28} {r['verdict']:7} {note[:420]}", flush=True)
    print("validation ok" if not bad else f"{bad} attempts did not give what they must")
    return bad


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "validate":
        rc = validate(sys.argv[2:] if sys.argv[2:] != ["all"] else [c.name for c in cases()])
        print(f"{time.time() - t0:.0f} s")
        sys.exit(1 if rc else 0)
    print(json.dumps(grade_box(CASES / sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=1))
