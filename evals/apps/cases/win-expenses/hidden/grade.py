"""Judge for win-expenses: copies publish/ into a throwaway copy of the Windows guest, then in its desktop session
drives the app with `winapp ui`: adds random expenses, tries a bad amount and an empty description, removes the
middle one, and reopens the app to see the list and total survive."""
import json
import random
import sys
from decimal import Decimal
from pathlib import Path

import win
from gradelib import done, verdict

work = Path(sys.argv[1])
IDS = ("launches", "title", "adds", "clears", "total", "rejects_amount", "requires_description", "removes", "survives_restart")
if not (work / "publish" / "Expenses.exe").is_file():
    verdict(dict.fromkeys(IDS, False), ["no publish/Expenses.exe"])

words = ["Lunch", "Taxi", "Books", "Coffee", "Paint", "Train", "Cinema", "Market", "Pharmacy", "Gift"]
descs = [f"{w} {random.randint(10, 99)}" for w in random.sample(words, 3)]
amounts = [Decimal(random.randint(100, 9999)) / 100 for _ in range(3)]
amounts[0] = amounts[0].quantize(Decimal("0.1"))  # one amount typed with a single decimal: shown as two
typed = [str(a) for a in amounts]
shown = [f"{d}: {a:.2f}" for d, a in zip(descs, amounts)]
bad = random.choice(["abc", "0", "-3", "12x"])

SCRIPT = r"""
$ErrorActionPreference = 'Continue'
$cases = '__JSON__' | ConvertFrom-Json
$obs = [ordered]@{}
function Get-Tree { $t = winapp ui inspect -a Expenses --depth 8 --json 2>$null | Out-String; if ($t) { $t | ConvertFrom-Json } else { $null } }
function Start-ExpensesApp {
  $p = Start-Process C:\app\Expenses.exe -PassThru
  for ($i = 0; $i -lt 40; $i++) { $w = winapp ui list-windows -a Expenses --json 2>$null | Out-String
    if ($w -and ($w | ConvertFrom-Json).Count -gt 0) { return @{p = $p; w = ($w | ConvertFrom-Json)} }; Start-Sleep -Milliseconds 500 }
  return @{p = $p; w = $null}
}
function Set-Field($name, $value) { if ($value -eq '') { winapp ui set-value $name '""' -a Expenses 2>&1 | Out-Null } else { winapp ui set-value $name $value -a Expenses 2>&1 | Out-Null } }
function Add-Expense($d, $a) { Set-Field 'Description' $d; Set-Field 'Amount' $a; winapp ui invoke Add -a Expenses 2>&1 | Out-Null; Start-Sleep -Milliseconds 400 }
Remove-Item C:\app\expenses.json -ErrorAction SilentlyContinue
$s = Start-ExpensesApp
$obs.windows = $s.w
if ($s.w) {
  $obs.start = Get-Tree
  Add-Expense $cases.descs[0] $cases.typed[0]
  $obs.after_one = Get-Tree
  $obs.desc_after = (winapp ui get-value Description -a Expenses --json 2>$null | Out-String)
  $obs.amount_after = (winapp ui get-value Amount -a Expenses --json 2>$null | Out-String)
  Add-Expense $cases.descs[1] $cases.typed[1]
  Add-Expense $cases.descs[2] $cases.typed[2]
  $obs.after_three = Get-Tree
  Add-Expense 'Bad one' $cases.bad
  $obs.after_bad = Get-Tree
  Add-Expense '' '5'
  $obs.after_empty = Get-Tree
  winapp ui invoke $cases.shown[1] -a Expenses --action select 2>&1 | Out-Null
  winapp ui invoke Remove -a Expenses 2>&1 | Out-Null; Start-Sleep -Milliseconds 400
  $obs.after_remove = Get-Tree
  Stop-Process -Id $s.p.Id -Force; Start-Sleep 1
  $obs.saved = Test-Path C:\app\expenses.json
  $s = Start-ExpensesApp
  $obs.reopened = if ($s.w) { Get-Tree } else { $null }
  Stop-Process -Id $s.p.Id -Force -ErrorAction SilentlyContinue
}
'JUDGE ' + ($obs | ConvertTo-Json -Depth 40 -Compress)
"""


def nodes(tree):
    """(type, name) of every element in the window's tree."""
    out = []

    def walk(es):
        for e in es or []:
            out.append((e.get("type"), e.get("name") or ""))
            walk(e.get("children"))
    for w in (tree or {}).get("windows", []):
        walk(w.get("elements"))
    return out


def items(tree):
    return [n for t, n in nodes(tree) if t == "ListItem"]


def texts(tree):
    return [n for t, n in nodes(tree) if t == "Text"]


def total(tree):
    return [n for n in texts(tree) if n.startswith("Total:")]


def text_value(raw):
    try:
        return json.loads(raw).get("text")
    except (ValueError, AttributeError):
        return None


try:
    with win.Guest() as g:
        g.put(work / "publish", r"C:\app")
        cases = {"descs": descs, "typed": typed, "shown": shown, "bad": bad}
        out = g.desk(SCRIPT.replace("__JSON__", json.dumps(cases).replace("'", "''")), timeout=300)
except win.GuestError as e:
    done("invalid", [str(e)])

line = [x for x in out.splitlines() if x.startswith("JUDGE ")]
if not line:
    done("invalid", ["the judge script printed nothing: " + out[-600:]])
o = json.loads(line[-1][6:])
why = []
wins = o.get("windows") or []
wins = wins.get("value", [wins]) if isinstance(wins, dict) else wins  # PowerShell 5.1 wraps arrays
c = {"launches": bool(wins)}
c["title"] = any(w.get("title") == "Expenses" for w in wins)
if not c["launches"]:
    verdict({**dict.fromkeys(IDS, False), "launches": False}, ["no window opened within 20 s"])

sum3 = sum(amounts)
want_after = [shown[0], shown[2]]
c["adds"] = items(o.get("after_one")) == shown[:1] and items(o.get("after_three")) == shown
c["clears"] = text_value(o.get("desc_after")) == "" and text_value(o.get("amount_after")) == ""
c["total"] = (total(o.get("start")) == ["Total: 0.00"] and total(o.get("after_three")) == [f"Total: {sum3:.2f}"]
              and total(o.get("after_remove")) == [f"Total: {sum3 - amounts[1]:.2f}"])
c["rejects_amount"] = items(o.get("after_bad")) == shown and "Invalid amount" in texts(o.get("after_bad"))
c["requires_description"] = items(o.get("after_empty")) == shown and "Description required" in texts(o.get("after_empty"))
c["removes"] = items(o.get("after_remove")) == want_after
c["survives_restart"] = bool(o.get("saved")) and items(o.get("reopened")) == want_after and \
    total(o.get("reopened")) == [f"Total: {sum3 - amounts[1]:.2f}"]

seen = {"start": (items(o.get("start")), total(o.get("start"))), "after_three": (items(o.get("after_three")), total(o.get("after_three"))),
        "after_bad": texts(o.get("after_bad")), "after_empty": texts(o.get("after_empty")),
        "after_remove": (items(o.get("after_remove")), total(o.get("after_remove"))), "reopened": items(o.get("reopened")),
        "fields_after_add": (text_value(o.get("desc_after")), text_value(o.get("amount_after")))}
for k, v in c.items():
    if not v:
        why.append(f"{k}: saw {json.dumps(seen, ensure_ascii=False)[:500]}")
        break
verdict(c, why, inputs={"descs": descs, "typed": typed, "bad": bad})
