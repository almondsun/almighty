"""Helpers for the phase-3 graders: find the dashboard a run built, serve it, set its filters and read
the numbers it shows. Runs inside the grader's bwrap, with the grader's own venv (Playwright) and the
system Chrome; the dashboard itself runs with the workspace's .venv."""
import contextlib
import json
import re
import socket
import subprocess
import time
from pathlib import Path

SKIP = {".venv", ".git", "node_modules", "__pycache__", ".uv-python", "hidden"}


def files(work, pattern):
    return [p for p in Path(work).rglob(pattern) if not SKIP & set(p.relative_to(work).parts)]


def kind_of(py):
    t = py.read_text(errors="ignore")
    if re.search(r"^\s*(import streamlit|from streamlit)", t, re.M):
        return "streamlit"
    if re.search(r"^\s*(from shiny|import shiny)", t, re.M):
        return "shiny"
    if re.search(r"^\s*(import panel|from panel)", t, re.M) and re.search(r"servable\(|pn\.serve|\.show\(", t):
        return "panel"
    if re.search(r"^\s*(import dash|from dash)", t, re.M) and "Dash(" in t:
        return "dash"
    return None


def find_apps(work, since=None):
    """Every dashboard in the workspace: (kind, path). `since` drops files that are byte-identical to
    the scaffold's (a dict path -> text), so an untouched starter app is not taken for the deliverable."""
    apps = []
    for py in files(work, "*.py"):
        k = kind_of(py)
        if k and not py.name.startswith("test"):
            apps.append((k, py))
    for h in files(work, "*.html"):
        if "<script" in h.read_text(errors="ignore") or "<table" in h.read_text(errors="ignore"):
            apps.append(("html", h))
    if since is not None:
        apps = [a for a in apps if since.get(str(a[1].relative_to(work))) != a[1].read_text(errors="ignore")] or apps
    return apps


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_port(port, seconds=60):
    end = time.time() + seconds
    while time.time() < end:
        with contextlib.suppress(OSError), socket.create_connection(("127.0.0.1", port), timeout=0.3):
            return True
        time.sleep(0.3)
    return False


@contextlib.contextmanager
def serve(work, kind, path):
    """Starts the app the way its framework runs it and yields the URL to open."""
    work = Path(work)
    py = str(work / ".venv" / "bin" / "python")
    port = free_port()
    if kind == "html":
        yield path.resolve().as_uri()
        return
    cmd = {
        "streamlit": [py, "-m", "streamlit", "run", str(path), "--server.headless=true", f"--server.port={port}",
                      "--server.address=127.0.0.1", "--browser.gatherUsageStats=false"],
        "shiny": [py, "-m", "shiny", "run", str(path), "--port", str(port), "--host", "127.0.0.1"],
        "panel": [py, "-m", "panel", "serve", str(path), "--port", str(port), "--address", "127.0.0.1",
                  "--allow-websocket-origin", f"127.0.0.1:{port}"],
        "dash": [py, str(path)],
    }[kind]
    env = {"PORT": str(port), "DASH_PORT": str(port), "PYTHONUNBUFFERED": "1"}
    import os
    log = open(Path(os.environ.get("TMPDIR", "/tmp")) / f"serve-{port}.log", "w")
    p = subprocess.Popen(cmd, cwd=path.parent, env=dict(os.environ, **env), stdout=log, stderr=subprocess.STDOUT)
    try:
        if kind == "dash" and not wait_port(port, 20):
            # A Dash app that ignores PORT runs on its own port: read it from the log.
            m = re.search(r"https?://127\.0\.0\.1:(\d+)", Path(log.name).read_text())
            port = int(m.group(1)) if m else 8050
        wait_port(port, 60)
        yield f"http://127.0.0.1:{port}/"
    finally:
        p.terminate()
        with contextlib.suppress(Exception):
            p.wait(10)
        p.kill()


@contextlib.contextmanager
def browser(cdn_dir=None):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", args=["--no-sandbox", "--disable-gpu"])
        ctx = b.new_context(viewport={"width": 1440, "height": 1000}, locale="es-CO")
        if cdn_dir:
            cache = json.loads((Path(cdn_dir) / "index.json").read_text()) if (Path(cdn_dir) / "index.json").exists() else {}

            def route(r):
                f = cache.get(r.request.url)
                if f:
                    r.fulfill(path=str(Path(cdn_dir) / f))
                elif r.request.url.startswith(("http://127.0.0.1", "file://", "data:", "ws://127.0.0.1")):
                    r.continue_()
                else:
                    r.abort()
            ctx.route("**/*", route)
        try:
            yield ctx
        finally:
            b.close()

DEEP = """
const deepAll = (sel, root = document) => {
  const out = [...root.querySelectorAll(sel)];
  for (const el of root.querySelectorAll('*')) if (el.shadowRoot) out.push(...deepAll(sel, el.shadowRoot));
  return out;
};
const deepText = (root = document.body) => {
  const parts = [root.innerText || ''];
  const skip = ['STYLE', 'SCRIPT', 'LINK', 'TEMPLATE'];
  const visit = r => {
    for (const el of r.querySelectorAll('*')) if (el.shadowRoot) {
      for (const ch of el.shadowRoot.children) if (!skip.includes(ch.tagName)) parts.push(ch.innerText || '');
      visit(el.shadowRoot);
    }
  };
  visit(root);
  return parts.join('\\n');
};
"""


def body_text(page):
    return page.evaluate("() => { " + DEEP + " return deepText(document.body); }")


def settle(page, seconds=2.5):
    """Waits for the page to stop changing: a framework app redraws after every input."""
    with contextlib.suppress(Exception):
        page.wait_for_load_state("networkidle", timeout=15000)
    last, stable, end = None, 0, time.time() + 30
    while time.time() < end:
        with contextlib.suppress(Exception):
            busy = page.evaluate("""() => !!document.querySelector('[data-testid="stStatusWidget"] [data-testid*="Running"], .shiny-busy, .recalculating, .pn-loading')""")
            t = body_text(page)
            if t == last and not busy:
                stable += 1
                if stable >= 2:
                    return t
            else:
                stable = 0
            last = t
        time.sleep(seconds / 2)
    return last or ""


def text(page):
    return settle(page)


# ---- numbers -------------------------------------------------------------------------------------

_NUM = re.compile(r"(?<![\w.,])[-−–]?\$?\s?\d[\d.,  ]*\d(?:\s?(?:mil millones|mil M|millones|mill\.|MM|mil|bn|[kKmMbB]))?(?![\w])|(?<![\w.,])[-−]?\$?\d(?:\s?[kKmMbB])?(?![\w.,])")
_SCALE = {"k": 1e3, "mil": 1e3, "mil m": 1e9, "mm": 1e6, "m": 1e6, "mill.": 1e6, "millones": 1e6, "b": 1e9, "bn": 1e9, "mil millones": 1e9}


def numbers(s):
    """Every number written in the text, read in both the Spanish and the English convention.
    Returns (value, tolerance) pairs: an abbreviated 1,2M carries half a unit of its last digit."""
    out = []
    s = s.replace("−", "-")
    for _ in range(3):  # "12 345": a plain space between thousands groups
        s = re.sub(r"(\d) (\d{3})(?!\d)", "\\1\u202f\\2", s)
    for m in _NUM.finditer(s):
        tok = m.group(0).strip()
        neg = tok[0] in "-−–"
        tok = tok.lstrip("-−–$ ").strip()
        suf = re.search(r"(mil millones|mil M|millones|mill\.|MM|mil|bn|[kKmMbB])$", tok)
        scale = _SCALE[suf.group(1).lower()] if suf else 1
        core = tok[: suf.start()].strip() if suf else tok
        core = re.sub(r"[\s  ]", "", core)
        cands = set()
        for dec in (".", ","):
            th = "," if dec == "." else "."
            c = core
            if c.count(dec) > 1:
                continue
            ip, _, fp = c.partition(dec)
            if th in ip and not re.fullmatch(r"\d{1,3}(" + re.escape(th) + r"\d{3})+", ip):
                continue
            try:
                v = float(ip.replace(th, "") + ("." + fp if fp else ""))
            except ValueError:
                continue
            tol = (0.5 * 10 ** -len(fp)) * scale if (fp and suf) else (0.5 * scale if suf else 0)
            cands.add((v * scale * (-1 if neg else 1), tol))
        out.extend(cands)
    return out


def shows(s, value, rel=0.005, abs_=0.0):
    """True when the text shows `value`: exactly up to rounding, or abbreviated (1,2 M)."""
    for v, tol in numbers(s):
        if tol > 0.05 * abs(value):  # "1 M" for 1,23 M is too coarse to tell a right number from a wrong one
            continue
        if abs(v - value) <= max(tol, rel * abs(value), abs_, 0.5 if abs(value) >= 100 else 0.005):
            return True
    return False


def shows_pct(s, frac, pts=0.15):
    """A share, written as 12,3 % or 0.123."""
    return any(abs(v - frac * 100) <= pts or abs(v - frac) <= pts / 100 for v, _ in numbers(s))


# ---- filters -------------------------------------------------------------------------------------

def choose(page, values, among):
    """Sets the control whose options are `among` (for example every region) to `values` only, whatever
    widget the dashboard used: a <select> (single or multiple), checkboxes, radios, buttons or pills,
    Streamlit's and Shiny's own selects. Returns how it did it, or None when no control fits."""
    values, among = list(values), list(among)
    js = """([values, among]) => { """ + DEEP + """
      const norm = s => (s || '').trim().toLowerCase();
      const want = new Set(values.map(norm)), all = among.map(norm);
      for (const sel of deepAll('select')) {
        if (sel.closest('.choices')) continue;  // a Choices.js widget (Bokeh's MultiChoice): driven below
        if (sel.selectize) {  // Shiny's selectize: the <select> keeps only the chosen options, so ask selectize
          const sz = sel.selectize, items = Object.values(sz.options);
          const key = o => norm(String(o[sz.settings.labelField] ?? o.text ?? o.value));
          if (all.filter(a => items.some(o => key(o) === a || norm(String(o[sz.settings.valueField])) === a)).length < Math.min(all.length, 2)) continue;
          if (!sel.multiple && values.length > 1) continue;
          const pick = items.filter(o => want.has(key(o)) || want.has(norm(String(o[sz.settings.valueField])))).map(o => o[sz.settings.valueField]);
          sz.setValue(sel.multiple ? pick : pick[0]);
          return 'selectize';
        }
        const opts = [...sel.options].map(o => norm(o.textContent || o.value));
        const vals = [...sel.options].map(o => norm(o.value));
        const hits = all.filter(a => opts.includes(a) || vals.includes(a)).length;
        if (hits < Math.min(all.length, 2)) continue;
        if (!sel.multiple && values.length > 1) continue;
        for (const o of sel.options) o.selected = want.has(norm(o.textContent)) || want.has(norm(o.value));
        sel.dispatchEvent(new Event('input', {bubbles: true}));
        sel.dispatchEvent(new Event('change', {bubbles: true}));
        if (window.jQuery) window.jQuery(sel).trigger('change');
        return 'select';
      }
      const boxes = deepAll('input[type=checkbox], input[type=radio]');
      const label = el => norm((el.labels && el.labels[0] ? el.labels[0].textContent : '') || el.value || el.getAttribute('aria-label'));
      const group = boxes.filter(b => all.includes(label(b)));
      if (group.length >= Math.min(all.length, 2)) {
        if (group[0].type === 'radio' && values.length > 1) return null;
        for (const b of group) { const on = want.has(label(b)); if (b.checked !== on) b.click(); }
        return 'boxes';
      }
      return null;
    }"""
    how = page.evaluate(js, [values, among])
    if how:
        return how
    if page.locator(".choices").count():
        how = _choices(page, values, among)
        if how:
            return how
    # Streamlit and Shiny selects are custom widgets: drive them like a user.
    if page.locator('[data-testid="stMultiSelect"], [data-testid="stSelectbox"]').count():
        return _streamlit_choose(page, values, among)
    how = _listbox(page, values, among)
    if how:
        return how
    how = _toggles(page, values, among)
    if how:
        return how
    # Buttons, pills and tabs: click the wanted value when one value is asked for.
    if len(values) == 1:
        for role in ("tab", "button", "radio", "option"):
            loc = page.get_by_role(role, name=re.compile(rf"^\s*{re.escape(values[0])}\s*$", re.I))
            if loc.count() == 1:
                loc.click()
                return role
    return None


def _listbox(page, values, among):
    """An ARIA combobox that opens a listbox of options (Material UI's Select, which Panel's pn.ui widgets
    use; react-select). Options carry aria-selected, or the chosen ones leave the list and show as chips
    with a delete icon inside the box. Removes and adds until exactly the wanted ones are chosen."""
    norm = lambda x: x.strip().lower()
    want, names = {norm(v) for v in values}, {norm(a) for a in among}
    chips = lambda box: {norm(t): c for c in box.locator("[role=button], .MuiChip-root").all()
                         if (t := c.inner_text()) and norm(t) in names}
    def menu(box):
        try:
            box.click(timeout=5000, position={"x": box.bounding_box()["width"] - 8, "y": 8})
        except Exception:
            with contextlib.suppress(Exception):
                box.click(timeout=5000)
        settle(page, 0.5)
        return {norm(o.inner_text()): o for o in page.get_by_role("option").all() if o.is_visible()}
    for box in page.get_by_role("combobox").all():
        opts = menu(box)
        page.keyboard.press("Escape")
        settle(page, 0.5)
        if len((set(opts) | set(chips(box))) & names) < min(len(names), 2):
            continue
        multi = box.get_attribute("aria-multiselectable") == "true" or bool(chips(box)) or \
            page.locator('[role=listbox][aria-multiselectable="true"]').count() > 0
        if not multi and len(want) > 1:
            return None
        for _ in range(len(names) + 1):
            have = chips(box)
            drop = [c for k, c in have.items() if k not in want]
            if drop:
                drop[0].locator("svg, .MuiChip-deleteIcon").last.click()
                settle(page, 0.5)
                continue
            opts = menu(box)
            wrong = [o for k, o in sorted(opts.items(), key=lambda ko: ko[0] not in want)
                     if k in names and (k in want) != (k in have or o.get_attribute("aria-selected") == "true")]
            page_done = not wrong
            if wrong:
                wrong[0].click()
                settle(page, 0.5)
            page.keyboard.press("Escape")
            settle(page, 0.5)
            if page_done or not multi:
                break
        settle(page)
        return "listbox"
    return None


def _toggles(page, values, among):
    """Chips or toggle buttons, one per option, that show which are on (aria-pressed, aria-checked,
    aria-selected, or an on/active/selected class). Clicks one at a time, as a user would, until exactly
    the wanted ones are on: first the wanted ones that are off, then the unwanted ones that are on."""
    read = """([among]) => { """ + DEEP + """
      const norm = s => (s || '').trim().toLowerCase();
      const on = e => ['aria-pressed', 'aria-checked', 'aria-selected'].some(a => e.getAttribute(a) === 'true')
        || /(^|[\\s_-])(on|active|selected|is-active|checked|activo)($|[\\s_-])/i.test(e.className || '');
      const out = {};
      for (const e of deepAll('button, [role=button], [role=switch], [role=checkbox], [role=option]')) {
        const t = norm(e.innerText || e.textContent);
        if (among.map(norm).includes(t) && !(t in out)) out[t] = on(e);
      }
      return out;
    }"""
    want = {v.strip().lower() for v in values}
    names = {a.strip().lower(): a for a in among}
    state = page.evaluate(read, [among])
    if len(state) < min(len(among), 2) or not any(state.values()) and len(values) == 1:
        return None
    for _ in range(3 * len(among)):
        if all(state.get(k, False) == (k in want) for k in names):
            return "toggles"
        miss = [k for k in names if k in want and not state.get(k)] or [k for k in names if k not in want and state.get(k)]
        loc = page.get_by_role("button", name=re.compile(rf"^\s*{re.escape(names[miss[0]])}\s*$", re.I))
        if loc.count() != 1:
            loc = page.get_by_text(re.compile(rf"^\s*{re.escape(names[miss[0]])}\s*$", re.I))
            if loc.count() != 1:
                return None
        loc.click()
        settle(page, 0.5)
        before, state = state, page.evaluate(read, [among])
        if state == before:  # the click shows no state: not a toggle group
            return None
    return None


def _streamlit_choose(page, values, among):
    for w in page.locator('[data-testid="stMultiSelect"], [data-testid="stSelectbox"]').all():
        multi = w.get_attribute("data-testid") == "stMultiSelect"
        w.locator("input").first.click()
        opts = [o.strip() for o in page.locator('[role="option"]').all_inner_texts()]
        page.keyboard.press("Escape")
        cur = [t.strip() for t in w.locator('[data-baseweb="tag"]').all_inner_texts()] if multi else []
        if sum(a in opts or a in cur for a in among) < min(len(among), 2):
            continue
        if not multi and len(values) > 1:
            return None
        if multi:
            while w.locator('[data-baseweb="tag"] [role="presentation"], [data-baseweb="tag"] svg').count():
                w.locator('[data-baseweb="tag"] [role="presentation"], [data-baseweb="tag"] svg').first.click()
                settle(page, 1)
        for v in values:
            w.locator("input").first.click()
            w.locator("input").first.fill(v)
            page.locator('[role="option"]').filter(has_text=re.compile(rf"^\s*{re.escape(v)}\s*$")).first.click()
            settle(page, 1)
        page.keyboard.press("Escape")
        return "streamlit"
    return None


def set_dates(page, a, b):
    """Sets a date range: Shiny's date-range input or a pair of date inputs (Shiny's or HTML's)."""
    return page.evaluate("""([a, b]) => { """ + DEEP + """
      const fire = el => { el.dispatchEvent(new Event('input', {bubbles: true})); el.dispatchEvent(new Event('change', {bubbles: true})); };
      const rng = document.querySelector('.shiny-date-range-input');
      if (rng && window.Shiny) {
        Shiny.setInputValue(rng.id, [a, b], {priority: 'event'});
        const ins = rng.querySelectorAll('input'); if (ins.length === 2) { ins[0].value = a; ins[1].value = b; }
        return 'shiny-range';
      }
      const two = [...document.querySelectorAll('.shiny-date-input')];
      if (two.length >= 2 && window.Shiny) {
        Shiny.setInputValue(two[0].id, a, {priority: 'event'}); Shiny.setInputValue(two[1].id, b, {priority: 'event'});
        return 'shiny-dates';
      }
      const html = deepAll('input[type=date]');
      if (html.length >= 2) { html[0].value = a; fire(html[0]); html[1].value = b; fire(html[1]); return 'html-dates'; }
      return null;
    }""", [a, b])


def _choices(page, values, among):
    """Bokeh's MultiChoice and other Choices.js widgets: remove the unwanted items, pick the wanted ones."""
    for box in page.locator(".choices").all():
        opts = box.locator("option, [data-value]").evaluate_all("els => els.map(e => e.getAttribute('data-value') || e.value)")
        if sum(a in opts for a in among) < min(len(among), 2):
            continue
        for v in among:
            item = box.locator(f'.choices__list--multiple .choices__item[data-value="{v}"] .choices__button')
            if v not in values and item.count():
                item.first.click()
                settle(page, 1)
        for v in values:
            if not box.locator(f'.choices__list--multiple .choices__item[data-value="{v}"]').count():
                box.locator(".choices__inner").click()
                box.locator(f'.choices__list--dropdown .choices__item--choice[data-value="{v}"]').first.click()
                settle(page, 1)
        page.keyboard.press("Escape")
        return "choices"
    return None
