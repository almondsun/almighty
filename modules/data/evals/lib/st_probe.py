"""Runs a Streamlit app with AppTest (in the app's own venv) and prints, as JSON, the text it shows in
each filter state. Usage: python st_probe.py <app.py> <states.json>, where states.json holds
{"among": [...], "states": [[label, values or null, page or null], ...]}."""
import json
import sys
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

app, spec = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
among = spec["among"]


def dump(at):
    out = []

    def walk(node):
        for ch in getattr(node, "children", {}).values() if isinstance(getattr(node, "children", None), dict) else []:
            walk(ch)
        t = type(node).__name__
        try:
            if t == "Metric":
                out.append(f"{node.label}: {node.value} {node.delta or ''}")
            elif t in ("Dataframe", "Table"):
                out.append(node.value.to_string())
            elif t in ("Markdown", "Text", "Caption", "Title", "Header", "Subheader", "Heading", "Code", "Latex", "Success", "Info", "Warning", "Error"):
                out.append(str(node.value))
            elif t == "UnknownElement" and node.type in ("html", "markdown"):
                out.append(str(getattr(node.proto, "body", "")))
            elif t == "UnknownElement" and node.type == "plotly_chart":  # the figure's JSON holds its numbers
                out.append(str(node.proto)[:300000])
            elif t in ("Json",):
                out.append(str(node.value))
        except Exception:
            pass
    walk(at._tree)
    return "\n".join(out)


def widgets(at):
    ws = []
    for kind in ("multiselect", "selectbox", "radio", "segmented_control", "pills"):
        try:
            ws += [(kind, w) for w in getattr(at, kind)]
        except Exception:
            pass
    return ws


def set_values(at, values):
    for kind, w in widgets(at):
        opts = [str(o) for o in w.options]
        if sum(a in opts for a in among) < min(len(among), 2):
            continue
        multi = kind == "multiselect" or (kind in ("segmented_control", "pills") and not w._is_single_select)
        if not multi and len(values) > 1:
            return None
        w.set_value(list(values) if multi else values[0])
        return kind
    return None


res = {}
for label, values, page in spec["states"]:
    at = AppTest.from_file(str(app), default_timeout=120)
    at.run()
    if page:
        at.switch_page(page)
        at.run()
    how = "default"
    if values is not None:
        how = set_values(at, values)
        if how is None:
            res[label] = {"how": None, "text": dump(at), "exc": None}
            continue
        # The first run of a session pays for loading; time a second change, as a user moving the filter would.
        t0 = time.time()
        at.run()
        took = time.time() - t0
    else:
        took = 0
    res[label] = {"how": how, "text": dump(at), "took": took, "exc": [str(e.value)[:300] for e in at.exception] or None}
print("ST_PROBE " + json.dumps(res))
