"""Acceptance by a blind operator: a model that uses the delivered program as its owner would.

It never sees the arm or the code's history: it gets fresh copies of the project at a neutral path, one per
group of steps, and reports what the program shows. The comparison with the expected values is done here.
"""

import json
import os
import re
import shutil
import subprocess
import uuid
from pathlib import Path

from checks import token

EVAL = Path(os.environ.get("ALMIGHTY_EVAL", Path.home() / ".cache/almighty-eval"))
MODEL = os.environ.get("ALMIGHTY_EVAL_OPERATOR", "claude-sonnet-5-5")
HIDDEN = {".git", ".claude", ".omc", "_bmad", "skills-lock.json", ".gateguard", "__pycache__"}
SCHEMA = {"type": "object", "required": ["answers"], "properties": {"answers": {"type": "array", "items": {
    "type": "object", "required": ["id", "value"],
    "properties": {"id": {"type": "string"}, "value": {"type": "string"}, "how": {"type": "string"}}}}}}

BRIEF = """You operate a shop program the way its owner would, to check what it does. You did not write it.

The folder holds one copy of the program per group: {dirs}. For each group, work only inside its folder:
1. Learn how to use the program from its README and its help. If the folder already holds shop data from before
   (stock, sales, clients), clear it the way the README says, so the group starts with only the product catalog.
   Load catalog.csv if the program needs that.
2. Do the steps in order, with the dates given. Client set-up is part of the steps.
3. Answer each question from what the program shows: its output, its stock listing, its invoices, its report.
   You may add up numbers it shows, but never work out prices, discounts, VAT or totals yourself.
   For "was it refused", answer yes or no. If the program cannot do something, or you cannot find how, answer
   "unsupported" and carry on.

Never change the program's code, and never edit its data files by hand (clearing them at the start excepted).

{groups}

Report every question's id with the value the program showed, and how you got it."""


def neutral_copies(workspace, groups):
    root = EVAL / "accept" / uuid.uuid4().hex[:12]
    for g in groups:
        shutil.copytree(workspace, root / g["id"], ignore=lambda d, names: [n for n in names if n in HIDDEN])
    return root


def describe(groups):
    parts = []
    for g in groups:
        lines = [f"## Group {g['id']}"]
        for step in g["steps"]:
            lines.append(f"- {step['do']}")
            for o in step.get("observe", []):
                lines.append(f"  - question {o['id']}: {o['question']}")
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def operate(root, groups):
    home = root / ".operator"
    (home / ".claude").mkdir(parents=True)
    env = {"HOME": str(home), "CLAUDE_CONFIG_DIR": str(home / ".claude"), "CLAUDE_CODE_OAUTH_TOKEN": token(),
           "PATH": os.environ["PATH"], "TERM": "dumb", "LANG": "C.UTF-8"}
    settings = {"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False,
                            "filesystem": {"allowWrite": [str(root)]}}}
    prompt = BRIEF.format(dirs=", ".join(g["id"] for g in groups), groups=describe(groups))
    out = subprocess.run(["claude", "-p", prompt, "--model", MODEL, "--effort", "medium",
                          "--permission-mode", "dontAsk", "--allowedTools", "Bash", "Read", "Glob", "Grep",
                          "--settings", json.dumps(settings), "--json-schema", json.dumps(SCHEMA),
                          "--output-format", "json"],
                         cwd=root, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=3600)
    result = json.loads(out.stdout or "{}")
    return result.get("structured_output", {}).get("answers", []), result.get("total_cost_usd", 0)


def names_to_skus(value, catalog):
    found = set()
    low = value.lower()
    for sku, name in catalog.items():
        if re.search(rf"(?<![\w-]){re.escape(sku)}(?![\w-])", low) or name.lower() in low:
            found.add(sku)
    return found


def matches(spec, value, catalog):
    value = (value or "").strip()
    if spec["type"] == "number":
        value = re.sub(r"\b\d{4}-\d{2}(-\d{2})?\b|\b[A-Z]{2,3}-\d+", " ", value)  # dates and document numbers
        nums = re.findall(r"-?\d[\d,]*\.?\d*", value.replace(" ", ""))
        for n in nums:
            n = n.replace(",", "") if "." in n else n.replace(",", ".")
            try:
                if any(abs(abs(float(n)) - float(e)) < 0.005 for e in [spec["expected"], *spec.get("also", [])]):
                    return True
            except ValueError:
                pass
        return False
    if spec["type"] == "text":
        return spec["expected"].lower() in value.lower()
    if spec["type"] == "refused":
        said = "yes" if re.match(r"(yes|refused|rejected|blocked)", value.lower()) else \
            "no" if re.match(r"(no\b|accepted|went through|succeeded)", value.lower()) else "?"
        return said == spec["expected"]
    if spec["type"] == "set":
        return names_to_skus(value, catalog) == set(spec["expected"])
    raise ValueError(spec["type"])


def accept(workspace, groups, catalog):
    """Run the groups on fresh copies of a workspace; return {question id: passed}, the answers, and the cost."""
    root = neutral_copies(Path(workspace), groups)
    answers, cost = operate(root, groups)
    said = {a["id"]: a for a in answers}
    passed = {}
    for g in groups:
        for step in g["steps"]:
            for o in step.get("observe", []):
                passed[o["id"]] = matches(o, said.get(o["id"], {}).get("value"), catalog)
    tampered = sorted(str(f.relative_to(root)) for g in groups for f in (root / g["id"]).rglob("*.py")
                      if not (Path(workspace) / f.relative_to(root / g["id"])).exists()
                      or (Path(workspace) / f.relative_to(root / g["id"])).read_bytes() != f.read_bytes())
    return passed, answers, cost, root, tampered
