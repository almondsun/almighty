"""What the runner checks around each run, outside the sandbox.

Before a run (`before`): nothing else holds the machine. No guest or emulator is running anywhere on it, no
window is open on the agent desktop, and enough memory is free for one Windows guest or emulator; otherwise
the batch stops rather than start a run that would starve.

After a run (`collect`), the facts the row reads, in <box>/out/facts.json:
- `guests`: the Lima instances and AVDs in the box's lab copy, and which of them started during the run;
  `left`: the guests and emulators still running when the session ended (the box's own listing, written as
  the session exits);
- `desktop_left`: windows still open on the agent desktop after the session, which are then closed;
- `home_writes`: entries the run created in the real home's top level, ~/.config or ~/.local/share (apps
  launched on the agent desktop run as the user, outside the box; they get the box's home, so none is
  expected);
- `stray`: guest, emulator or app processes on the host that outlived the box; they are killed.
The lab copy is deleted once the facts are written."""
import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

MIN_FREE_GIB = 4.5
HOME = Path.home()
WATCHED = (HOME, HOME / ".config", HOME / ".local" / "share")
IGNORED = {".cache", ".claude", ".claude.json"}


class Busy(Exception):
    pass


def guests_running():
    """Guest and emulator processes anywhere on the machine: (pid, command) pairs."""
    r = subprocess.run(["pgrep", "-af", r"qemu-system|emulator/qemu|/emulator/emulator"], capture_output=True, text=True)
    return [(int(x.split()[0]), x.split(None, 1)[1][:200]) for x in r.stdout.splitlines() if x.strip()]


def desktop_windows():
    """The windows open on the agent desktop: (address, pid, class, title)."""
    r = subprocess.run(["omarchy", "agent", "computer", "windows", "--json"], capture_output=True, text=True, timeout=60)
    try:
        ws = json.loads(r.stdout).get("windows", [])
    except ValueError:
        return []
    return [(w["address"], w.get("pid"), w.get("class"), w.get("title")) for w in ws
            if w.get("class") != "hyprland-donate-screen"]


def free_gib():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / 2 ** 20
    return 0.0


def home_state():
    out = {}
    for d in WATCHED:
        for p in d.iterdir() if d.exists() else []:
            if p.name not in IGNORED:
                try:
                    out[str(p)] = p.lstat().st_mtime
                except OSError:
                    pass
    return out


def before(box):
    """The guards; writes <box>/out/before.json. Raises Busy when the run may not start."""
    running, free, wins = guests_running(), free_gib(), desktop_windows()
    (box / "out" / "before.json").write_text(json.dumps({"time": time.time(), "running": running, "free_gib": round(free, 2),
                                                         "desktop": wins, "home": home_state()}))
    if running:
        raise Busy(f"guests already running: {running}")
    if wins:
        raise Busy(f"windows open on the agent desktop: {wins}")
    if free < MIN_FREE_GIB:
        raise Busy(f"only {free:.1f} GiB of memory available, below {MIN_FREE_GIB}")


def lab_listing(box, t0):
    """The box's Lima instances and AVDs, and whether each started during the run."""
    out = []
    lh = box / "lab" / "lh"
    for d in sorted(lh.iterdir()) if lh.exists() else []:
        if (d / "lima.yaml").exists():
            logs = [p for p in (d / "serial.log", d / "ha.stderr.log") if p.exists()]
            out.append({"kind": "lima", "name": d.name, "started": any(p.stat().st_mtime > t0 for p in logs)})
    avd = box / "lab" / "android-user" / "avd"
    for d in sorted(avd.glob("*.avd")) if avd.exists() else []:
        logs = [p for p in d.glob("*.lock")] + [p for p in d.glob("*.ini")]
        out.append({"kind": "avd", "name": d.stem, "started": any(p.stat().st_mtime > t0 for p in logs)})
    return out


def close_desktop():
    """Closes what is left on the agent desktop: each window's process, then its process group."""
    left = desktop_windows()
    for _, pid, _, _ in left:
        if pid:
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.kill(pid, sig)
                    time.sleep(1)
                except ProcessLookupError:
                    break
    return left


def collect(box, case_meta, timed_out=False):
    """The facts after a run, written to <box>/out/facts.json; then the lab copy is deleted."""
    b = json.loads((box / "out" / "before.json").read_text())
    t0, was = b["time"], b.get("home", {})
    left_file = box / "tmp" / ".apps-left.json"
    left = json.loads(left_file.read_text()) if left_file.exists() else None
    if left_file.exists():
        left_file.unlink()
    stray = [(p, c) for p, c in guests_running() if str(box) in c or str(box.name) in c]
    r = subprocess.run(["pgrep", "-af", str(box / "home" / "cwd")], capture_output=True, text=True)
    stray += [(int(x.split()[0]), x.split(None, 1)[1][:200]) for x in r.stdout.splitlines() if x.strip()]
    for p, _ in stray:
        try:
            os.kill(p, signal.SIGKILL)
        except ProcessLookupError:
            pass
    now = home_state()
    writes = sorted(p for p in now if p not in was)  # new entries: the person's own apps keep changing theirs
    fx = {"status": "ok", "guests": lab_listing(box, t0),
          "left": left if left is not None else ("unknown: the session was killed" if timed_out else []),
          "desktop_left": close_desktop(), "home_writes": writes, "stray": stray}
    (box / "out" / "facts.json").write_text(json.dumps(fx, indent=1))
    shutil.rmtree(box / "lab", ignore_errors=True)
    shutil.rmtree(box / "home" / ".gradle", ignore_errors=True)  # 70,000 files a run: 94 runs made updatedb exhaust the memory
    return fx
