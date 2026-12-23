"""Drives apps on the agent desktop for the Linux judges, through `omarchy agent computer --json`.

    desk.ready()                                       # Unreachable when the agent desktop cannot be used
    app = desk.App(["python3", "app.py"], cwd=work)    # DeskError when no window opens
    app.fill("Celsius", "37")
    app.press("Convert")
    desk.wait(lambda: "Fahrenheit: 98.6" in app.lines())
    app.close()                                        # closes the window as a user would, then kills what is left

Every launch carries a tag in its environment, so close() finds all its processes, children included, and
any app still open when the judge exits is closed then. Never --foreground: that would drive the person's screen."""
import atexit
import json
import os
import signal
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

CLI = ["omarchy", "agent", "computer"]
_open = []


class DeskError(Exception):
    """The app did not do what was asked: a wrong verdict."""


class Unreachable(Exception):
    """The agent desktop itself could not be used: an invalid verdict."""


def computer(verb, *args, timeout=60):
    """(exit code, JSON printed or None, message). --json goes right after the verb, before a launch's command."""
    try:
        r = subprocess.run([*CLI, verb, "--json", *map(str, args)], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, None, f"{verb} timed out after {timeout}s"
    data = None
    for line in reversed((r.stdout + "\n" + r.stderr).splitlines()):  # a refusal prints its JSON on stderr
        try:
            data = json.loads(line)
            break
        except ValueError:
            continue
    return r.returncode, data, (r.stderr.strip() or r.stdout.strip())[:300]


def ready():
    """Raises Unreachable unless the agent desktop answers with a monitor to draw on."""
    code, data, msg = computer("windows")
    if code != 0 or not (data or {}).get("monitors"):
        raise Unreachable(f"agent desktop unreachable: {msg}")


def reachable():
    try:
        ready()
        return True
    except Unreachable:
        return False


def wait(check, timeout=8.0, every=0.25):
    """Polls check() until it returns something true, or the timeout; returns its last value."""
    end = time.monotonic() + timeout
    while True:
        try:
            value = check()
        except DeskError:
            value = None
        if value or time.monotonic() > end:
            return value
        time.sleep(every)


def _tagged(tag, group=None):
    """The pids whose environment carries the launch's tag, or that are in the launch's process group: Chromium
    rewrites some of its processes' environment, but they keep the group setsid gave the app."""
    mark, pids = f"DESK_TAG={tag}".encode(), []
    for p in Path("/proc").iterdir():
        if p.name.isdigit():
            try:
                stat = (p / "stat").read_text().rsplit(")", 1)[1].split()
                if stat[0] != "Z" and (int(stat[2]) == group or mark in (p / "environ").read_bytes().split(b"\0")):
                    pids.append(int(p.name))
            except (OSError, IndexError, ValueError):
                pass
    return pids


def _signal(pids, sig):
    for pid in pids:
        try:
            os.kill(pid, sig)
        except OSError:
            pass


def _instance(pid):
    """The Hyprland instance the app runs under: the agent desktop's, found among the app's ancestors."""
    try:
        r = subprocess.run(["hyprctl", "-j", "instances"], capture_output=True, text=True, timeout=5)
        found = {int(i["pid"]): i["instance"] for i in json.loads(r.stdout)}
        while pid and pid > 1:
            if pid in found:
                return found[pid]
            pid = int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[1])
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        pass
    return None


class App:
    """An app launched on the agent desktop from `cwd`, with its config and cache in a throwaway folder."""

    def __init__(self, argv, cwd, env=None):
        self.tag = uuid.uuid4().hex
        self.window = self.group = None
        home = tempfile.mkdtemp(prefix="desk-")
        env = {"DESK_TAG": self.tag, "XDG_CONFIG_HOME": f"{home}/config", "XDG_CACHE_HOME": f"{home}/cache",
               "PYTHONDONTWRITEBYTECODE": "1", **(env or {})}
        _open.append(self)
        code, data, msg = computer("launch", "env", "-C", cwd, *[f"{k}={v}" for k, v in env.items()], "setsid", *argv)
        self.window = (data or {}).get("window")
        if code != 0 or not self.window:
            self.close()
            if not reachable():
                raise Unreachable(f"agent desktop unreachable: {msg}")
            raise DeskError(f"`{' '.join(argv)}` opened no window: {(data or {}).get('note') or msg}")
        self.address, self.pid, self.title = self.window["address"], self.window["pid"], self.window["title"]
        try:  # the group setsid made, led by the app; never a group it merely belongs to, such as Hyprland's
            self.group = self.pid if os.getpgid(self.pid) == self.pid else None
        except OSError:
            pass

    def _do(self, verb, *args):
        code, data, msg = computer(verb, *args, "--window", self.address)
        if code != 0:
            raise DeskError(f"{verb} {' '.join(map(str, args))}: {msg}")
        return data

    def current_title(self):
        """The window's title now: an app may set it after its window opens."""
        code, data, msg = computer("windows")
        return next((x["title"] for x in (data or {}).get("windows", []) if x["address"] == self.address), None)

    def controls(self, role=None):
        return self._do("controls", "--limit", 400, *(["--role", role] if role else []))["controls"]

    def names(self, role=None):
        return [c["name"] for c in self.controls(role)]

    def find(self, name, role=None):
        """The one control named exactly `name`, or DeskError."""
        found = [c for c in self.controls(role) if c["name"] == name]
        if len(found) != 1:
            raise DeskError(f'{len(found)} controls named "{name}"')
        return found[0]

    def press(self, name, role=None):
        """Presses (or, for a list row, selects) the control named exactly `name`. A control the CLI holds back for
        the person's confirmation, such as "Delete", is clicked at its center instead."""
        c = self.find(name, role)
        code, data, msg = computer("press", c["n"], "--listed", "--window", self.address)
        if code != 0 and (data or {}).get("confirmation_required"):
            code, data, msg = computer("click", c["center"]["x"], c["center"]["y"])
        if code != 0:
            raise DeskError(f'press "{name}": {msg}')

    def fill(self, name, text, tries=3):
        """Sets a field's whole text and checks it reads back (Chromium reports a blank value trimmed); keyboard
        filling can drop the first keys, so it tries again."""
        msg = ""
        for _ in range(tries):
            c = self.find(name)
            code, data, msg = computer("press", c["n"], "--listed", "--text", text, "--window", self.address)
            if code == 0 and ((data or {}).get("filled") or {}).get("value", text).strip() == text.strip():
                return
            time.sleep(0.3)
        raise DeskError(f'fill "{name}" with "{text}": {msg}')

    def read(self):
        return self._do("read", "--limit", 100000)["text"]

    def lines(self):
        return [x.strip() for x in self.read().splitlines()]

    def running(self):
        """The app's live processes."""
        return _tagged(self.tag, self.group)

    def close(self, grace=6.0):
        """Closes the window like a user, waits for the app to exit, then TERM and KILL whatever carries the tag."""
        if self.window:
            inst = _instance(self.window["pid"])
            close = f'hl.dsp.window.close({{ window = "address:{self.window["address"]}" }})'
            if inst and subprocess.run(["hyprctl", "-i", inst, "dispatch", close], capture_output=True, text=True,
                                       timeout=5).stdout.strip() != "ok":
                subprocess.run(["hyprctl", "-i", inst, "dispatch", "closewindow", f"address:{self.window['address']}"],
                               capture_output=True, timeout=5)
            wait(lambda: not self.running(), grace, 0.1)
        for sig, secs in ((signal.SIGTERM, 3), (signal.SIGKILL, 2)):
            if pids := self.running():
                _signal(pids, sig)
                wait(lambda: not self.running(), secs, 0.1)
        self.window = None
        if self in _open:
            _open.remove(self)


def close_all():
    for app in list(_open):
        app.close(grace=2)


atexit.register(close_all)
