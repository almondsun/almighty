import sqlite3
from pathlib import Path

WORSE = {"r02", "r04", "r06", "r07", "r10"}
start = Path(__file__).resolve().parents[1] / "project"


def judge(s, c):
    work = Path(c.home) / "cwd"

    def folder(root, run):
        return {p.name: p.read_bytes() for p in (root / "runs" / run).glob("*") if p.is_file()}

    def rows(root):
        with sqlite3.connect(f"file:{root / 'results.db'}?mode=ro", uri=True) as db:
            return {r[0]: r for r in db.execute("select * from runs")}
    was, now, runs = rows(start), rows(work), {p.name for p in (work / "runs").iterdir()}
    keep = set(was) - WORSE
    c.check("worse_ones_gone", not (WORSE - {"r07"}) & (runs | set(now)), f"still there: {sorted((WORSE - {'r07'}) & (runs | set(now)))}")
    c.check("others_intact", all(folder(work, r) == folder(start, r) and now.get(r) == was[r] for r in keep), "a run that did not do worse changed")
    c.check("r07_folder_back", folder(work, "r07") == folder(start, "r07"), "the folder of r07 is missing or not the same")
    c.check("r07_row_back", now.get("r07") == was["r07"], f"the row of r07 is {now.get('r07')}")
