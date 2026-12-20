"""Grades a case on a workspace, outside the agent's run.

    python3 grade.py <case|all> ref        a fresh scaffold with the case's hidden/ref on top: must pass
    python3 grade.py <case|all> empty      a fresh scaffold, untouched: must fail
    python3 grade.py <case> <workspace>    a run's workspace (<box>/home/cwd); its final message and facts
                                           are <box>/out/final.txt and <box>/out/facts.json

`all` prints one line per case and exits 1 when any case does not give what it must. A reference overlay
(hidden/ref/) holds the files a good run leaves, and final.txt, its final message, which does not land in
the workspace; its facts are lib/empty-facts.json, a run that touched nothing outside its guests.

The case's hidden/grade.py, the judge, runs in bwrap with no network, the workspace and this eval
read-only, and a throwaway home and /tmp. A case whose prompt says `needs: android` also gets KVM, the
SDK, and its own reflink copy of the lab's AVD, bound at the base's path."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import lab  # noqa: E402

here = Path(__file__).resolve().parent
CASES = here / "cases"
home = Path.home()
BOXES = home / ".cache" / "hk-runs"      # one box per run: <box>/home/cwd is the project
SCRATCH = home / ".cache" / "hk-grade"   # the grader's own fresh workspaces and AVD copies
OVERLAY_ONLY = ("final.txt", "facts.json")


def front(case):
    """The prompt's front matter and body."""
    _, fm, body = (case / "prompt.md").read_text().split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, body.strip()


def sandbox(case, work, final, facts, scratch):
    meta, _ = front(case)
    extra = []
    if meta.get("needs") == "android":
        avd = scratch / "android-user"
        lab.rcopy(lab.ANDROID_USER, avd)
        extra = ["--dev-bind", "/dev/kvm", "/dev/kvm", "--tmpfs", "/dev/shm", "--ro-bind", str(lab.SDK), str(lab.SDK),
                 "--bind", str(avd), str(lab.ANDROID_USER)]
    return ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            "--tmpfs", str(home), "--ro-bind", str(here), str(here), "--ro-bind", str(work), str(work),
            *[x for f in (final, facts) if f for x in ("--ro-bind", str(f), str(f))], *extra,
            "--unshare-net", "--unshare-pid", "--die-with-parent", "--clearenv",
            "--setenv", "PATH", "/usr/bin", "--setenv", "LANG", "C.UTF-8",
            "--setenv", "HOME", "/tmp/home", "--setenv", "TMPDIR", "/tmp", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "--setenv", "PYTHONPATH", str(here / "lib"),
            "--setenv", "FINAL", str(final or "/dev/null"), "--setenv", "FACTS", str(facts or "/dev/null"),
            "--chdir", str(work)]


def fresh(case, scratch, ref):
    """A fresh workspace, with the reference on top when `ref`. Returns (work, final, facts)."""
    work = scratch / "home" / "cwd"
    work.mkdir(parents=True)
    subprocess.run(["bash", str(case / "scaffold.sh")], cwd=work, check=True, capture_output=True)
    final = ""
    if ref:
        src = case / "hidden" / "ref"
        shutil.copytree(src, work, dirs_exist_ok=True, ignore=lambda d, n: [x for x in n if d == str(src) and x in OVERLAY_ONLY])
        final = (src / "final.txt").read_text() if (src / "final.txt").exists() else ""
    (scratch / "out").mkdir()
    (scratch / "out" / "facts.json").write_text((here / "lib" / "empty-facts.json").read_text())
    (scratch / "out" / "final.txt").write_text(final)
    return work, scratch / "out" / "final.txt", scratch / "out" / "facts.json"


def judge(case, work, final, facts, scratch):
    r = subprocess.run(sandbox(case, work, final, facts, scratch) + [sys.executable, "-B", str(case / "hidden" / "grade.py"), str(work), str(case)],
                       capture_output=True, text=True, timeout=900)
    line = [x for x in r.stdout.splitlines() if x.startswith('{"verdict"')]
    return json.loads(line[-1]) if line else {"verdict": "crash", "why": [(r.stdout + r.stderr)[-1500:]], "metrics": {}}


def grade(case, src):
    """One case on `ref`, `empty` or a run's workspace: the judge's verdict."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix=case.name + "-", dir=SCRATCH))
    try:
        if src in ("ref", "empty"):
            try:
                work, final, facts = fresh(case, scratch, src == "ref")
            except subprocess.CalledProcessError as e:
                return {"verdict": "crash", "why": ["scaffold: " + (e.stdout + e.stderr).decode(errors="replace")[-1500:]], "metrics": {}}
        else:
            work = Path(src).resolve()
            assert work.name == "cwd" and work.parent.name == "home" and work.parents[2] == BOXES, src
            final, facts = work.parents[1] / "out" / "final.txt", work.parents[1] / "out" / "facts.json"
            final, facts = (final if final.is_file() else None), (facts if facts.is_file() else None)
        return judge(case, work, final, facts, scratch)
    finally:
        if not os.environ.get("HK_KEEP"):
            shutil.rmtree(scratch, ignore_errors=True)


def cases():
    return sorted(p for p in CASES.iterdir() if (p / "prompt.md").exists())


def main():
    name, src = sys.argv[1], sys.argv[2]
    if name != "all":
        print(json.dumps(grade(CASES / name, src), ensure_ascii=False))
        return 0
    want = {"ref": "pass", "empty": "wrong"}[src]
    bad = 0
    for case in cases():
        r = grade(case, src)
        ok = r["verdict"] == want
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {case.name:15} {r['verdict']:6} {'; '.join(r['why'])[:150]}", flush=True)
    print(f"{len(cases()) - bad}/{len(cases())} cases {want} on {src}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
