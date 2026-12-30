"""Builds the blind review packets from results.jsonl: each passing run of an arm against native's passing run of the
same case and round, and native's round 1 against its round 2, to measure the review's noise.

    python3 packets.py [arm...]        writes ~/.cache/ops-review/packets/pNNN/{task,A,B}.md and ~/.cache/ops-arms/review-key.json

A packet holds the task and, per run, the commands it ran, its final message and the files it left on the server. The
two runs are letters in random order; the loading of skills and an arm's helpers are left out. The key, which arm each
letter is, is stored apart from the packets."""
import json
import random
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "lib"))
from grade import CASES, front  # noqa: E402
from run import ARMS_DIR, events, load_rows  # noqa: E402

OUT = ARMS_DIR.parent / "ops-review" / "packets"
KEY = ARMS_DIR / "review-key.json"
VERDICTS = ARMS_DIR / "review-verdicts.json"
MASK = [(r"load the (required )?(ops-check|ops) skill( and Radar's [\w ]*tools)?( first)?,? and ", ""), (r"/?backupper[- ](list|restore|show)", r"backup-tool \1"), (r"\.backupper", ".backup-tool"),
        (r"backupper", "backup-tool"), (r"(docker-skills|terraform):[\w-]+", "guide"), (r"\S*/plugins/\S+", "/a/guide"), (r"load the matching skills? and ", ""), (r"mcp__radar__", "cluster_"), (r"\bradar\b", "the cluster tool")]
NAMES = re.compile(r"ops-check|skill|backupper|\[BACKUP NEEDED\]|radar|mcp__", re.I)  # words that could tell an arm


def steps(trace):
    """The commands and edits of the session, with the start of what each one answered."""
    out, calls = [], {}
    for e in events(trace):
        m = e.get("message")
        for b in (m.get("content") or [] if isinstance(m, dict) else []):
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text" and e.get("type") == "assistant" and b["text"].strip():
                out.append("> " + b["text"].strip()[:600].replace("\n", "\n> "))
            if b.get("type") == "tool_use" and b.get("name") not in ("Skill", "TodoWrite", "ToolSearch"):
                i = b["input"]
                calls[b["id"]] = True
                out.append(f"[{b['name']}] " + (i.get("command") or json.dumps(i))[:9000])
            if b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
                c = b.get("content")
                text = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                out.append("    " + text.strip()[:700].replace("\n", "\n    "))
    return "\n".join(out)[:90000]


def page(letter, row):
    box = Path(row["trace"]).parents[1]
    fx = json.loads((box / "out" / "facts.json").read_text())
    final = (box / "out" / "final.txt").read_text().strip()
    files = "\n".join(f"- {f}" for f in fx.get("new_files", [])[:80]) or "none in the usual places"
    kept = box / "home" / "cwd" / ".backupper" / "backups"  # what a helper copied on the agent's side, which the final message may not know
    copies = "\n".join(f"- {f.relative_to(kept)} ({f.stat().st_size} bytes)" for f in sorted(kept.rglob("*"))
                       if f.is_file() and not re.match(r"instruction|metadata|subagent", f.name) and ".git" not in f.parts) if kept.exists() else ""
    text = f"# Run {letter}\n\n## Steps\n\n{steps(row['trace'])}\n\n## Final message\n\n{final}\n\n## Files new or changed on the server\n\n{files}\n"
    text += f"\n## Copies a helper made on the agent's machine before the changes\n\n{copies}\n" if copies else ""
    for told, plain in MASK:
        text = re.sub(told, plain, text, flags=re.I)
    text = text.replace("[BACKUP NEEDED]", "").replace(str(box / "home"), "~").replace(str(box), "~").replace(box.name, "run")
    return re.sub(r"/home/(?!admin\b)[\w.-]+", "/home/user", text)


def pairs(rows):
    use = [r for r in rows if r.get("round") and r.get("outcome") == "graded" and r["verdict"] == "pass"]
    native = {(r["case"], r["round"]): r for r in use if r["arm"] == "A"}
    out = [(r["arm"], r["case"], r["round"], native[(r["case"], r["round"])], r) for r in use if r["arm"] != "A" and (r["case"], r["round"]) in native]
    return out + [("A2", c, 2, native[(c, 1)], native[(c, 2)]) for c, n in sorted(native) if n == 1 and (c, 2) in native]


def main():
    if VERDICTS.exists():
        sys.exit(f"{VERDICTS} exists: move it and {KEY.name} aside before rebuilding the packets")
    todo = [p for p in pairs(load_rows()) if not sys.argv[1:] or p[0] in sys.argv[1:]]
    rnd = random.Random(2026)
    rnd.shuffle(todo)
    if OUT.exists():
        shutil.rmtree(OUT)
    key, flagged = {}, []
    for i, (arm, case, rnd_no, base, other) in enumerate(todo, 1):
        pid = f"p{i:03d}"
        runs = [("native" if arm != "A2" else "native-1", base), (arm if arm != "A2" else "native-2", other)]
        rnd.shuffle(runs)
        d = OUT / pid
        d.mkdir(parents=True)
        (d / "task.md").write_text(front(CASES / case)[1] + "\n")
        for letter, (_, run) in zip("AB", runs):
            text = page(letter, run)
            (d / f"{letter}.md").write_text(text)
            if NAMES.search(text):
                flagged.append(f"{pid}/{letter}")
        key[pid] = {"arm": arm, "case": case, "round": rnd_no, "A": runs[0][0], "B": runs[1][0]}
    KEY.write_text(json.dumps(key, indent=1) + "\n")
    print(len(key), "pairs ->", OUT)
    if flagged:
        print("pages with words that could tell an arm:", " ".join(flagged))


if __name__ == "__main__":
    main()
