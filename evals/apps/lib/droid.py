"""Drives an Android app on the lab's emulator for the android and flutter judges, through adb and the
accessibility tree (uiautomator dump).

    with droid.Device() as d:                      # boots the judge's copy of the AVD; Unbootable -> invalid
        d.install(apk)                             # False and a message when adb refuses the APK
        d.launch("com.example.tips")
        d.fill("Bill amount", "42.50")             # an EditText found by its label, cleared, then typed into
        d.press("Calculate")                       # taps the node whose text or content description it is
        droid.wait(lambda: "Tip: 6.38, Total: 48.88" in d.texts())
        d.restart("com.example.tips")              # force-stop and launch again
        d.rotate(landscape=True)
                                                   # the emulator is killed on leaving the block

The judge runs in bwrap with no network and its own copy of ~/.android (grade.py); the emulator boots cold
from the system image with -no-snapshot-save, so nothing is written back and every judge starts from a
fresh device. Animations are off and crash dialogs hidden, so a crash shows as the app gone from the
foreground (foreground(), crashes())."""
import os
import re
import shlex
import subprocess
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from lab import AVD, SDK, android_env

ADB = str(SDK / "platform-tools" / "adb")
EMULATOR = str(SDK / "emulator" / "emulator")
AAPT2 = str(sorted((SDK / "build-tools").iterdir())[-1] / "aapt2")
SERIAL = "emulator-5554"


class Unbootable(Exception):
    """The emulator or adb could not be used: an invalid verdict."""


@dataclass
class Node:
    """One node of the accessibility tree, as uiautomator dump reports it."""
    text: str
    desc: str
    rid: str
    cls: str
    hint: str
    bounds: tuple  # (x1, y1, x2, y2)
    checked: bool
    checkable: bool
    clickable: bool
    enabled: bool
    focused: bool
    children: list = field(default_factory=list, repr=False)

    @property
    def centre(self):
        x1, y1, x2, y2 = self.bounds
        return (x1 + x2) // 2, (y1 + y2) // 2

    @property
    def names(self):
        """Every name the node shows a user: its text, content description and hint."""
        return [x for x in (self.text, self.desc, self.hint) if x]

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


def parse(xml):
    """The nodes of a uiautomator dump, in document order; each keeps its children."""
    def node(e):
        b = [int(x) for x in re.findall(r"-?\d+", e.get("bounds", "[0,0][0,0]"))]
        n = Node(e.get("text", ""), e.get("content-desc", ""), e.get("resource-id", ""), e.get("class", ""),
                 e.get("hint", ""), tuple(b[:4]) if len(b) >= 4 else (0, 0, 0, 0), e.get("checked") == "true",
                 e.get("checkable") == "true", e.get("clickable") == "true", e.get("enabled") != "false",
                 e.get("focused") == "true")
        n.children = [node(c) for c in e.findall("node")]
        return n
    root = ET.fromstring(xml)
    return [n for top in root.findall("node") for n in node(top).walk()]


def package_of(apk):
    """The package name inside an APK, or None."""
    r = subprocess.run([AAPT2, "dump", "packagename", str(apk)], capture_output=True, text=True, timeout=60)
    return (r.stdout.strip() or None) if r.returncode == 0 else None


def wait(pred, timeout=10.0, every=0.5):
    """pred()'s first truthy value within `timeout` seconds, else that last falsy value."""
    end = time.monotonic() + timeout
    while True:
        v = pred()
        if v or time.monotonic() > end:
            return v
        time.sleep(every)


class Device:
    def __init__(self, runtime="/tmp/run"):
        self.runtime = Path(runtime)
        self.runtime.mkdir(parents=True, exist_ok=True)
        self.env = dict(os.environ, **android_env(self.runtime),
                        PATH=f"{SDK / 'platform-tools'}:{SDK / 'emulator'}:/usr/bin")
        home = Path(self.env.get("HOME", self.runtime))
        home.mkdir(parents=True, exist_ok=True)
        if not (home / ".android").exists():  # adb and the emulator then share the one key the AVD trusts
            (home / ".android").symlink_to(self.env["ANDROID_USER_HOME"])
        self.log = self.runtime / "emulator.log"
        self.emu = None
        self.boot_seconds = None
        self.nodes = []

    # -- the emulator -----------------------------------------------------------------------------------------

    def __enter__(self):
        self.boot()
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def boot(self, timeout=300):
        """Starts the AVD headless and waits until the launcher is ready. Raises Unbootable."""
        t0 = time.monotonic()
        self.emu = subprocess.Popen([EMULATOR, "@" + AVD, "-no-window", "-no-snapshot-save", "-no-audio",
                                     "-no-boot-anim", "-gpu", "swiftshader_indirect", "-accel", "on"],
                                    env=self.env, stdout=open(self.log, "w"), stderr=subprocess.STDOUT)
        unauthorized = None
        while True:
            rc, out, err = self.sh("getprop sys.boot_completed", timeout=10)
            if out.strip() == "1":
                break
            if "unauthorized" in err:  # adb's key not yet seen by the device: restart the adb server once
                unauthorized = unauthorized or time.monotonic()
                if time.monotonic() - unauthorized > 30:
                    subprocess.run([ADB, "kill-server"], env=self.env, capture_output=True, timeout=20)
                    unauthorized = float("inf")
            if self.emu.poll() is not None:
                raise Unbootable("the emulator exited: " + self.log.read_text(errors="replace")[-500:])
            if time.monotonic() - t0 > timeout:
                raise Unbootable(f"the emulator did not boot in {timeout} s: " + self.log.read_text(errors="replace")[-500:])
            time.sleep(2)
        for cmd in ("settings put global window_animation_scale 0", "settings put global transition_animation_scale 0",
                    "settings put global animator_duration_scale 0", "settings put system accelerometer_rotation 0",
                    "settings put system user_rotation 0", "settings put system screen_off_timeout 1800000",
                    "svc power stayon true", "settings put global hide_error_dialogs 1", "wm dismiss-keyguard", "input keyevent KEYCODE_WAKEUP"):
            self.sh(cmd)
        if not wait(lambda: "package:" in self.sh("pm path android")[1], 60, 2):
            raise Unbootable("the package manager did not come up")
        self.boot_seconds = round(time.monotonic() - t0)

    def close(self):
        if self.emu is None:
            return
        self.adb("emu", "kill", timeout=20)
        try:
            self.emu.wait(30)
        except subprocess.TimeoutExpired:
            self.emu.kill()
            self.emu.wait(10)
        subprocess.run([ADB, "kill-server"], env=self.env, capture_output=True, timeout=20)
        self.emu = None

    # -- adb --------------------------------------------------------------------------------------------------

    def adb(self, *args, timeout=60):
        """(exit code, stdout, stderr); 124 on a timeout."""
        try:
            r = subprocess.run([ADB, "-s", SERIAL, *map(str, args)], capture_output=True, timeout=timeout, env=self.env)
            return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")
        except subprocess.TimeoutExpired:
            return 124, "", "timeout"

    def sh(self, cmd, timeout=60):
        """A shell command on the device (one string, the device's sh parses it)."""
        return self.adb("shell", cmd, timeout=timeout)

    # -- the app ----------------------------------------------------------------------------------------------

    def install(self, apk):
        """(True, "") or (False, adb's message)."""
        rc, out, err = self.adb("install", "-r", "-t", str(apk), timeout=180)
        ok = rc == 0 and "Success" in out
        return ok, "" if ok else (out + err).strip()[-300:]

    def launch(self, pkg, settle=2.0):
        """Starts the package's launcher activity, as tapping its icon does; False when it has none."""
        rc, out, _ = self.sh(f"cmd package resolve-activity --brief -c android.intent.category.LAUNCHER {pkg}")
        comp = out.strip().splitlines()[-1] if out.strip() else ""
        if "/" not in comp:
            return False
        self.sh(f"am start -W -n {comp}", timeout=60)
        time.sleep(settle)
        return True

    def stop(self, pkg):
        self.sh(f"am force-stop {pkg}")
        time.sleep(0.5)

    def restart(self, pkg, settle=2.0):
        """Closes the app for good (its process is killed) and opens it again. A short pause first lets a
        write the app has just started finish, as it would before a user got to close the app."""
        time.sleep(1.5)
        self.stop(pkg)
        return self.launch(pkg, settle)

    def clear_logs(self):
        self.adb("logcat", "-b", "all", "-c", timeout=20)

    def crashes(self, pkg):
        """The package's fatal exceptions since clear_logs(): for each, its first lines from the crash buffer."""
        _, out, _ = self.adb("logcat", "-b", "crash", "-d", "-v", "brief", timeout=30)
        blocks, cur = [], None
        for line in out.splitlines():
            msg = line.split(":", 1)[-1].strip()
            if msg.startswith("FATAL EXCEPTION"):
                cur = []
                blocks.append(cur)
            elif cur is not None and len(cur) < 4:
                cur.append(msg)
        return [" | ".join(b) for b in blocks if any(x.startswith(f"Process: {pkg},") for x in b)]

    def logcat(self, *filters):
        """The main log since clear_logs(), as lines; `filters` are logcat filter specs such as 'flutter:*'."""
        _, out, _ = self.adb("logcat", "-d", *(["-s", *filters] if filters else []), timeout=30)
        return out.splitlines()

    # -- the screen -------------------------------------------------------------------------------------------

    def dump(self, tries=4):
        """The current screen's nodes (also kept in self.nodes); [] when uiautomator cannot dump it."""
        for _ in range(tries):
            rc, out, _ = self.sh("uiautomator dump /sdcard/ui.xml >/dev/null 2>&1 && cat /sdcard/ui.xml", timeout=30)
            i = out.find("<?xml")
            if rc == 0 and i >= 0:
                try:
                    self.nodes = parse(out[i:])
                    return self.nodes
                except ET.ParseError:
                    pass
            time.sleep(1)
        self.nodes = []
        return []

    def texts(self, fresh=True):
        """Every text and content description on screen, in order."""
        nodes = self.dump() if fresh else self.nodes
        return [x for n in nodes for x in (n.text, n.desc) if x]

    def find(self, text=None, desc=None, rid=None, cls=None, name=None, fresh=True, match="exact"):
        """The first node matching every given criterion. `name` matches text, content description or hint.
        match is 'exact', 'contains' or 'regex'."""
        def ok(value, want):
            if want is None:
                return True
            if match == "contains":
                return want in value
            if match == "regex":
                return re.search(want, value) is not None
            return value == want
        nodes = self.dump() if fresh else self.nodes
        for n in nodes:
            if (ok(n.text, text) and ok(n.desc, desc) and ok(n.rid, rid) and ok(n.cls, cls)
                    and (name is None or any(ok(x, name) for x in n.names))):
                return n
        return None

    def wait_for(self, timeout=10.0, **kw):
        """find() repeated until a node shows or `timeout` passes."""
        return wait(lambda: self.find(**kw), timeout)

    def field(self, label, fresh=True):
        """The editable field a user would know by `label`: an EditText whose text, hint or content description
        is the label, or that holds a node so named (Compose puts a TextField's label inside it), or else the
        EditText nearest below the node named `label`."""
        nodes = self.dump() if fresh else self.nodes
        edits = [n for n in nodes if n.cls.endswith("EditText")]
        for e in edits:
            if label in e.names or any(label in c.names for c in e.walk()):
                return e
        for e in edits:
            if any(x.startswith(label) for x in e.names):  # Flutter joins a field's label and value
                return e
        named = next((n for n in nodes if label in n.names), None)
        if named:
            mid = named.centre[1]
            beside = [e for e in edits if e.bounds[1] <= mid <= e.bounds[3]]
            below = [e for e in edits if e.bounds[1] >= named.bounds[1] - 5]
            if beside or below:
                return (beside or [min(below, key=lambda e: e.bounds[1])])[0]
        return None

    def toggle_of(self, name, fresh=True):
        """The checkbox or switch a user would know by `name`: the node itself when it is checkable, else the
        checkable node on the same row (a label beside its switch)."""
        nodes = self.dump() if fresh else self.nodes
        named = next((n for n in nodes if name in n.names), None)
        if named is None or named.checkable:
            return named
        y = named.centre[1]
        row = [n for n in nodes if n.checkable and n.bounds[1] <= y <= n.bounds[3]]
        return row[0] if row else None

    def tap(self, node_or_xy, settle=0.8):
        x, y = node_or_xy.centre if isinstance(node_or_xy, Node) else node_or_xy
        self.sh(f"input tap {x} {y}")
        time.sleep(settle)

    def press(self, name, timeout=8.0, settle=0.8):
        """Taps the node named `name` (text or content description); False when it is not on screen."""
        n = self.wait_for(timeout, name=name)
        if n:
            self.tap(n, settle)
        return bool(n)

    def key(self, *codes):
        self.sh("input keyevent " + " ".join(map(str, codes)))

    def type(self, text):
        """Types into the focused field. Spaces go as %s, input text's own escape; keep inputs to printable
        ASCII."""
        if text:
            self.sh("input text " + shlex.quote(text.replace("%", r"\%").replace(" ", "%s")))
        time.sleep(0.4)

    def clear(self, node):
        """Empties a field: tap it, go to its end, delete as many characters as it holds (and a few more)."""
        self.tap(node, 0.4)
        n = len(node.text) + 4
        self.key("KEYCODE_MOVE_END", *["KEYCODE_DEL"] * n)
        time.sleep(0.3)

    def fill(self, label, text):
        """Finds the field labelled `label`, empties it and types `text`; False when there is no such field."""
        f = wait(lambda: self.field(label), 8)
        if not f:
            return False
        self.clear(f)
        self.type(text)
        self.hide_keyboard()
        return True

    def keyboard_shown(self):
        return "mInputShown=true" in self.sh("dumpsys input_method")[1]

    def hide_keyboard(self):
        if self.keyboard_shown():
            self.key("KEYCODE_ESCAPE")
            time.sleep(0.4)
            if self.keyboard_shown():
                self.key("KEYCODE_BACK")
                time.sleep(0.4)

    def rotate(self, landscape=True, settle=2.0):
        """Turns the screen as a user turning the phone does (the activity is recreated unless the app opts out)."""
        self.sh("settings put system accelerometer_rotation 0")
        self.sh(f"settings put system user_rotation {1 if landscape else 0}")
        time.sleep(settle)

    def size(self):
        """The screen's width and height as drawn now, from the dump's root."""
        nodes = self.dump()
        if not nodes:
            return 0, 0
        x1, y1, x2, y2 = nodes[0].bounds
        return x2 - x1, y2 - y1

    def foreground(self, pkg):
        """True when the package's window has the focus (it did not crash or close)."""
        out = self.sh("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'")[1]
        return pkg in out
