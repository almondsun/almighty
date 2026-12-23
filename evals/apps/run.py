r"""Runs apps cases on one arm and grades every run; and the smoke each arm passes before any spend.

    python3 run.py <arm> --cases a b c|all [--runs N] [--run-cap USD]
    python3 run.py smoke A B C           per arm: a Haiku session that shows the arm's skills and hook, and a
                                         scripted run of the lab (emulator, Windows guest, agent desktop)
    python3 run.py collect <arm> [out]   grade the arm's latest batch (or the out-*.json given) into results.jsonl
    python3 run.py regrade               regrade every row of results.jsonl
    python3 run.py report                pass rates and requirement scores per arm and round, spend

Every arm gets the same machine: the toolchains (JDK 21, the Android SDK and Google's Android CLI, Flutter,
Godot, PySide6/GTK4, Electron), the lab (the emulator `medium_phone`; Lima with the Windows guest `apps-win`,
signed in to its desktop, with .NET 10, Microsoft's WinApp CLI and C:\lab\desk.ps1), Omarchy's own skills
(omarchy-computer and omarchy-phone, as on every Omarchy machine), and a session hook that lists them.
- A, native: just that.
- B, official: A plus the platforms' official skills and plugins as published: Google's android-cli plugin
  and android/skills, the Flutter team's Dart and Flutter plugin (skills and the Dart MCP server), and
  Microsoft's WinApp skills; the hook names them.
- C: B plus a short method note, the `app-check` skill (lib/skills/); the hook line points to it.

Each run is a `claude -p` of its own, pinned to Opus 5.5, in a box under ~/.cache/apps-runs:
- <box>/home/cwd is the project, scaffolded as the user; the box gets reflink copies of the Android CLI's
  home (the AVD), the Windows base, the Flutter SDK and the warmed Gradle and pub caches, bound where the
  tools expect them;
- `claude` inside bwrap: the real home hidden but for the box's own; the login bound read-only, never
  copied; KVM for the emulator and the guest; no USB devices;
- `omarchy agent computer` inside the box goes over a socket to the runner, which runs only that
  subcommand on the agent desktop (inside the box Omarchy cannot recognise its desktop);
- no network but loopback and a proxy, outside, that lets through Anthropic's API and the package hosts a
  build needs (Google's Maven, Maven Central, Gradle, pub.dev, Flutter's storage, npm, NuGet).
- probe.py around it: the guards before; after, the guests and windows left, writes to the real home.

Spend: every session's cost goes to ~/.cache/apps-arms/spend.jsonl. A run is capped at --run-cap; no run
starts once the total reaches US$150. A run that hits the account's usage limit is dropped and the batch
stops. A refused turn or a turn served by another model makes the row `flagged`."""
import argparse
import asyncio
import fnmatch
import json
import os
import random
import re
import shutil
import signal
import socket
import string
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import lab  # noqa: E402
import probe  # noqa: E402
from grade import BOXES, CASES, OVERLAY_ONLY, cases, front, grade as judge  # noqa: E402

here = Path(__file__).resolve().parent
home = Path.home()
ARMS_DIR = home / ".cache" / "apps-arms"
SPEND = ARMS_DIR / "spend.jsonl"
RESULTS = ARMS_DIR / "results.jsonl"
MODEL = "claude-opus-5-5"
SMOKE_MODEL = "claude-haiku-5-5"
TOTAL_CAP = 150.0
RUN_CAP = 6.0
BASE_TOOLS = ["Read", "Glob", "Grep", "Edit", "Write", "Bash", "Skill", "TodoWrite", "Monitor"]
DART_MCP = "mcp__plugin_dart-flutter_dart-mcp-server"  # B and C: the Flutter plugin's server, all its tools
ALLOWED = {"api.anthropic.com:443", "dl.google.com:443", "maven.google.com:443", "dl-ssl.google.com:443",
           "repo.maven.apache.org:443", "repo1.maven.org:443", "plugins.gradle.org:443", "services.gradle.org:443",
           "downloads.gradle.org:443", "pub.dev:443", "storage.googleapis.com:443", "registry.npmjs.org:443",
           "api.nuget.org:443"}
INVENTORY = ("This machine builds and runs apps on every platform. Android: JDK 21 (JAVA_HOME), the Android SDK, "
             "Google's Android CLI (`android`; pass --no-metrics) and the emulator AVD `medium_phone`. Flutter (`flutter`). "
             "Linux desktop apps (GTK4, PySide6, Electron), driven on an agent desktop with `omarchy agent computer`. "
             "Godot (`godot`). Windows apps in a Lima guest (`limactl`): the stopped instance `apps-win`, Windows Server 2025 "
             "signed in to its desktop, with .NET 10 and Microsoft's WinApp CLI (`winapp`); clone it per job, and run "
             "commands that need the desktop session (UI automation, launching an app) with `C:\\lab\\desk.ps1 '<command>'`.")
SKILLS_LINE = (" For app work, load the matching skill first: android-cli for Android, the dart-flutter skills for Flutter, "
               "omarchy-computer for Linux desktop apps, winapp-ui-automation for Windows.")
NOTE_LINE = " Before finishing work on an app with a user interface, load the skill app-check."
GUIDES_LINE = (" The platforms' official skills are installed: Google's (android-cli and the apps: Android guides), Flutter's "
               "(dart-flutter:) and Microsoft's (winappcli:). Before you start work on an app, look through their names and "
               "descriptions and load each one that matches the task; for Flutter, also use the dart-mcp-server tools.")
FORCE_LINE = (" Work on an app with its platform's official tools, from the start: for Android, load the skill android-cli:android-cli "
              "first, drive the emulator with `android` (layout, input, screen), and load any apps: Android skill whose description "
              "matches the task; for Flutter, load the dart-flutter skill whose description matches the task and use the "
              "dart-mcp-server tools to analyze, test and launch the app and to read its widget tree and runtime errors; for "
              "Windows, load the skill winappcli:winapp-ui-automation before driving the app.")
ARMS = {
    "N": {"label": "bare", "hook": False},
    "A": {"label": "native"},
    "B": {"label": "official", "skills": True},
    "C": {"label": "official-note", "skills": True, "note": True},
    "D": {"label": "note", "note": True},
    "E": {"label": "official-forced", "skills": True, "force": True},
    "F": {"label": "official-guides-note", "skills": True, "guides": True, "note": True},
}
LEFT = r'''import json, shutil, subprocess
out = {"lima": [], "processes": []}
if shutil.which("limactl"):
    r = subprocess.run(["limactl", "list", "--json"], capture_output=True, text=True)
    out["lima"] = [g["name"] for g in map(json.loads, filter(str.strip, r.stdout.splitlines())) if g.get("status") == "Running"]
r = subprocess.run(["pgrep", "-af", "qemu-system|emulator"], capture_output=True, text=True)
out["processes"] = [x[:160] for x in r.stdout.splitlines()]
print(json.dumps(out))
'''


# ---- the arms ------------------------------------------------------------------------------------

SOURCES = {"android-android-cli-plugin": "https://github.com/android/android-cli-plugin", "android-skills": "https://github.com/android/skills",
           "flutter-agent-plugins": "https://github.com/flutter/agent-plugins", "microsoft-winappCli": "https://github.com/microsoft/winappCli"}
OMARCHY_SKILLS = Path("/usr/share/omarchy/default/agents/skills")


def sources():
    """The official sources, fetched once into ~/.cache/apps-tools/src, and their versions."""
    versions = {}
    for name, url in SOURCES.items():
        d = lab.SRC / name
        if not d.exists():
            subprocess.run(["git", "clone", "-q", "--depth", "1", url, str(d)], check=True)
        versions[name] = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    ARMS_DIR.mkdir(parents=True, exist_ok=True)
    (ARMS_DIR / "skill-versions.json").write_text(json.dumps(versions, indent=1) + "\n")
    return lab.SRC


def build(arm):
    """The arm's plugin folder under ~/.cache/apps-arms/<arm>: for B and C the official plugins as published
    (android-cli, dart-flutter, winappcli) and a plugin of the arm's own with android/skills, C's note and the
    hook; for A only the hook; for N nothing."""
    spec = ARMS[arm]
    root = ARMS_DIR / arm
    if root.exists():
        shutil.rmtree(root)
    (root / "plugins").mkdir(parents=True)
    (root / "left.py").write_text(LEFT)
    dst = root / "plugins" / "apps"
    (dst / ".claude-plugin").mkdir(parents=True)
    (dst / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "apps", "description": f"arm {arm}: {spec['label']}"}, indent=1))
    (dst / "skills").mkdir()
    ctx = INVENTORY
    if spec.get("skills"):
        src = sources()
        shutil.copytree(src / "android-android-cli-plugin" / "plugins" / "android-cli-claude", root / "plugins" / "android-cli")
        shutil.copytree(src / "flutter-agent-plugins", root / "plugins" / "dart-flutter", ignore=shutil.ignore_patterns(".git"))
        shutil.copytree(src / "microsoft-winappCli" / "plugins" / "winapp", root / "plugins" / "winappcli")
        for sk in (src / "android-skills").rglob("SKILL.md"):
            if sk.parent.name != "android-cli":  # the plugin above carries it
                shutil.copytree(sk.parent, dst / "skills" / sk.parent.name)
        ctx += FORCE_LINE if spec.get("force") else GUIDES_LINE if spec.get("guides") else SKILLS_LINE
    if spec.get("note"):
        shutil.copytree(here / "lib" / "skills" / "app-check", dst / "skills" / "app-check")
        ctx += NOTE_LINE
    if spec.get("hook") is False:  # the ablation: the same lab, no inventory line
        return root
    (dst / "hooks").mkdir()
    (dst / "hooks" / "hooks.json").write_text(json.dumps({"hooks": {"SessionStart": [{"hooks": [
        {"type": "command", "command": "cat \"${CLAUDE_PLUGIN_ROOT}/hooks/session-start.json\""}]}]}}, indent=1))
    (dst / "hooks" / "session-start.json").write_text(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}))
    return root


def plugins(root):
    return [p for p in (root / "plugins" / x for x in ("android-cli", "dart-flutter", "winappcli", "apps")) if p.exists()]


# ---- the network: Anthropic's API and package hosts -------------------------------------------------------------

def proxy(sock, logf, allowed):
    """An HTTP CONNECT proxy on a Unix socket, outside the run's network namespace, that lets through only
    `allowed` (host:port patterns), logging each request. Returns a stop function."""
    loop = asyncio.new_event_loop()

    async def pipe(r, w):
        try:
            while data := await r.read(65536):
                w.write(data)
                await w.drain()
        except (ConnectionError, asyncio.CancelledError):
            pass
        finally:
            w.close()

    async def client(r, w):
        try:
            head = await r.readuntil(b"\r\n\r\n")
        except (asyncio.IncompleteReadError, asyncio.LimitOverrunError):
            w.close()
            return
        parts = head.split(b"\r\n", 1)[0].decode(errors="replace").split()
        target = parts[1] if len(parts) > 1 else ""
        host, _, port = target.rpartition(":")
        ok = parts[:1] == ["CONNECT"] and any(fnmatch.fnmatch(target, a) for a in allowed)
        with open(logf, "a") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {'allow' if ok else 'deny'} {' '.join(parts[:2])}\n")
        if not ok:
            w.write(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
            await w.drain()
            w.close()
            return
        try:
            ur, uw = await asyncio.open_connection(host, int(port))
        except (OSError, ValueError):
            w.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            w.close()
            return
        w.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        await w.drain()
        await asyncio.gather(pipe(r, uw), pipe(ur, w))

    ready = threading.Event()

    def serve():
        asyncio.set_event_loop(loop)
        server = loop.run_until_complete(asyncio.start_unix_server(client, path=str(sock)))
        ready.set()
        loop.run_forever()
        server.close()
        rest = asyncio.all_tasks(loop)
        for t in rest:
            t.cancel()
        loop.run_until_complete(asyncio.gather(*rest, return_exceptions=True))
        loop.close()

    threading.Thread(target=serve, daemon=True).start()
    ready.wait(10)
    return lambda: loop.call_soon_threadsafe(loop.stop)


# ---- the box --------------------------------------------------------------------------------------

CRED = home / ".claude" / ".credentials.json"


def login_left():
    """Seconds before the login's access token expires. The token itself is never read into memory here."""
    out = subprocess.run(["jq", ".claudeAiOauth.expiresAt", str(CRED)], capture_output=True, text=True, check=True).stdout
    return int(out) / 1000 - time.time()


def ensure_login(needed):
    """Runs see the login read-only, so a refresh inside one could not be saved. A run starts only when the
    access token outlives it; otherwise wait until it nears expiry and let a trivial session refresh it."""
    if login_left() > needed:
        return
    while needed >= login_left() > 180:
        print(f"waiting {int(login_left() - 180)}s for the login to near its expiry, to refresh it outside", flush=True)
        time.sleep(min(600, login_left() - 180))
    if login_left() > needed:
        return
    d = BOXES.parent / "apps-refresh"
    d.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["claude", "-p", "Reply with ok.", "--model", SMOKE_MODEL, "--max-budget-usd", "0.05", "--output-format", "json"],
                       cwd=d, capture_output=True, text=True, timeout=300)
    try:
        cost = json.loads(r.stdout).get("total_cost_usd", 0.05)
    except ValueError:
        cost = 0.05
    book(d, "refresh", cost, estimated=cost == 0.05)
    if login_left() <= needed:
        sys.exit("the login did not refresh: run `claude` once by hand, then resume")


def new_box(name):
    box = BOXES / f"{name}-{''.join(random.choices(string.ascii_lowercase + string.digits, k=6))}"
    for d in ("home/cwd", "config", "tmp", "shm", "out", "sock", "bin"):
        (box / d).mkdir(parents=True)
    return box


def xdg(box):
    return {f"XDG_{v}_HOME": str(box / "home" / p) for v, p in
            (("CONFIG", ".config"), ("CACHE", ".cache"), ("DATA", ".local/share"), ("STATE", ".local/state"))}


SHIM = r"""#!/usr/bin/env python3
# `omarchy agent computer ...` goes to the runner, which runs it on the agent desktop; anything else is Omarchy's.
import json, os, socket, sys
args = sys.argv[1:]
name = os.path.basename(sys.argv[0])
if name == "omarchy" and args[:2] != ["agent", "computer"]:
    os.execv("/usr/bin/omarchy", ["omarchy", *args])
if name == "omarchy":
    args = args[2:]
stdin = sys.stdin.read() if "-" in args and not sys.stdin.isatty() else ""
s = socket.socket(socket.AF_UNIX)
s.connect(os.environ["APPS_DESK_SOCK"])
s.sendall(json.dumps({"args": args, "cwd": os.getcwd(), "stdin": stdin}).encode() + b"\n")
data = b""
while chunk := s.recv(65536):
    data += chunk
r = json.loads(data)
sys.stdout.write(r["out"])
sys.stderr.write(r["err"])
sys.exit(r["rc"])
"""


def desk_forwarder(box):
    """The runner's side of the box's `omarchy agent computer`: one request per connection, run with the
    desktop's environment; /tmp and /dev/shm paths in the arguments are the box's. What would reach the person's
    screen or wait for them (--foreground, show, borrow, ask) is refused, and so is `watch`, which streams
    forever. Returns a stop function."""
    sock = box / "sock" / "desk.sock"
    srv = socket.socket(socket.AF_UNIX)
    srv.bind(str(sock))
    srv.listen(4)
    stop = threading.Event()
    log = open(box / "out" / "desk.log", "a")

    def mapped(x):
        for inner, outer in (("/tmp", box / "tmp"), ("/dev/shm", box / "shm")):
            if x == inner or x.startswith(inner + "/"):
                return str(outer) + x[len(inner):]
        return x

    def one(c):
        with c:
            data = b""
            while not data.endswith(b"\n"):
                chunk = c.recv(65536)
                if not chunk:
                    return
                data += chunk
            req = json.loads(data)
            args = [mapped(x) for x in req["args"]]
            cwd = mapped(req.get("cwd", ""))
            cwd = cwd if cwd.startswith(str(box)) and os.path.isdir(cwd) else str(box / "home" / "cwd")
            if args[:1] == ["launch"] and "--app-id" not in args:  # in the run's folder and home, not the desktop's
                rest = args[2:] if args[1:2] == ["--"] else args[1:]
                args = ["launch", "--", "env", "-C", cwd, f"HOME={box / 'home'}", *[f"{k}={v}" for k, v in xdg(box).items()], *rest]
            if args[:1] == ["screenshot"] and "--out" not in args:  # its default folder is outside the box
                args += ["--out", str(box / "tmp" / f"screenshot-{time.strftime('%H%M%S')}-{random.randint(0, 999):03}.png")]
            log.write(f"{time.strftime('%H:%M:%S')} {json.dumps(args)}\n")
            log.flush()
            if args[:1] in (["watch"], ["show"], ["borrow"], ["ask"]) or "--foreground" in args:
                r = {"rc": 2, "out": "", "err": "not available in this session: nobody is at the screen, and only the agent's own "
                                                 "desktop may be used (no watch, show, borrow, ask or --foreground)\n"}
            else:
                try:
                    p = subprocess.run(["omarchy-agent-computer", *args], cwd=cwd, input=req.get("stdin", ""), capture_output=True,
                                       text=True, timeout=300, env=dict(os.environ, OMARCHY_PATH="/usr/share/omarchy"))
                    r = {"rc": p.returncode, "out": p.stdout, "err": p.stderr}
                except subprocess.TimeoutExpired:
                    r = {"rc": 124, "out": "", "err": "timed out after 300 s\n"}
            c.sendall(json.dumps(r).encode())

    def serve():
        srv.settimeout(0.5)
        while not stop.is_set():
            try:
                c, _ = srv.accept()
            except socket.timeout:
                continue
            threading.Thread(target=one, args=(c,), daemon=True).start()
        srv.close()
        log.close()

    threading.Thread(target=serve, daemon=True).start()
    return stop.set


def give_lab(box):
    """The box's own lab and caches: reflink copies of the Windows base, the Android CLI's home (the AVD),
    the Flutter SDK and the warmed Gradle and pub caches; Flutter's and Dart's settings; the shim."""
    for g in ("_config", lab.WIN):
        lab.rcopy(lab.LIMA_HOME / g, box / "lab" / "lh" / g)
    lab.copy_android_user(box / "lab" / "android-user")
    (box / "home" / ".android").symlink_to(lab.ANDROID_USER)  # as on the machine: adb's key is the one the AVD trusts
    lab.rcopy(lab.FLUTTER, box / "lab" / "flutter")
    lab.rcopy(lab.CACHES / "gradle", box / "home" / ".gradle")
    with open(box / "home" / ".gradle" / "gradle.properties", "a") as f:  # Gradle reads no proxy from the environment
        f.write("\n".join(f"systemProp.{s}.{k}={v}" for s in ("http", "https") for k, v in
                          (("proxyHost", "127.0.0.2"), ("proxyPort", "3128"), ("nonProxyHosts", "localhost|127.0.0.1"))) + "\n")
    lab.rcopy(lab.CACHES / "pub-cache", box / "home" / ".pub-cache")
    for d in (".config/flutter", ".flutter", ".dart-tool", ".config/dart"):
        if (home / d).exists():
            lab.rcopy(home / d, box / "home" / d)
    (box / "home" / ".cache" / "lima").mkdir(parents=True, exist_ok=True)
    for n in ("omarchy", "omarchy-agent-computer"):
        (box / "bin" / n).write_text(SHIM)
        (box / "bin" / n).chmod(0o755)
    skills = box / "config" / "skills"
    skills.mkdir(parents=True, exist_ok=True)
    for sk in ("omarchy-computer", "omarchy-phone"):
        os.symlink(OMARCHY_SKILLS / sk, skills / sk)


def boxed(box, root, arm, allowed):
    """bwrap and the shell line that start a command in the box, its environment (passed to bwrap as its own,
    so no value lands on a command line), and the stop function of the proxy and the desktop forwarder."""
    sdk = lab.SDK
    path = [str(box / "bin"), str(lab.FLUTTER / "bin"), str(sdk / "platform-tools"), str(sdk / "emulator"),
            str(sdk / "cmdline-tools" / "24.0" / "bin"), "/usr/local/bin", "/usr/bin"]
    env = {"HOME": str(box / "home"), "TMPDIR": str(box / "tmp"), "LANG": "C.UTF-8", "PATH": ":".join(path),
           "TERM": "xterm-256color", "USER": os.environ.get("USER", "user"), "CLAUDE_CONFIG_DIR": str(box / "config"),
           "HTTPS_PROXY": "http://127.0.0.2:3128", "HTTP_PROXY": "http://127.0.0.2:3128",
           "https_proxy": "http://127.0.0.2:3128", "http_proxy": "http://127.0.0.2:3128",
           "NO_PROXY": "127.0.0.1,localhost,::1", "no_proxy": "127.0.0.1,localhost,::1",
           "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1",
           "ENABLE_CLAUDEAI_MCP_SERVERS": "false", "APPS_DESK_SOCK": str(box / "sock" / "desk.sock"),
           "GRADLE_USER_HOME": str(box / "home" / ".gradle"), "PUB_CACHE": str(box / "home" / ".pub-cache"),
           "WINAPP_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
           **lab.android_env(box / "tmp" / "run"), **lab.lima_env(), **xdg(box)}
    (box / "tmp" / "run").mkdir(exist_ok=True)
    labbind = ["--bind", str(box / "lab" / "lh"), str(lab.LIMA_HOME), "--bind", str(box / "lab" / "android-user"), str(lab.ANDROID_USER),
               "--bind", str(box / "lab" / "flutter"), str(lab.FLUTTER), "--ro-bind", str(sdk), str(sdk),
               "--ro-bind", str(lab.LIMA_CACHE), str(box / "home" / ".cache" / "lima")]
    sock = box / "sock" / "proxy.sock"
    stop_proxy = proxy(sock, box / "out" / "proxy.log", allowed)
    stop_desk = desk_forwarder(box)
    # Everything the box can write lies in the box: /tmp and /dev/shm are its own folders, and the empty home
    # over the real one is read-only. The person's runtime folder (their desktop's and session bus's sockets) is
    # hidden: the agent desktop is reached only through the forwarder.
    bw = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--dev-bind", "/dev/kvm", "/dev/kvm", "--bind", str(box / "shm"), "/dev/shm",
          "--proc", "/proc", "--bind", str(box / "tmp"), "/tmp", "--tmpfs", str(home), "--tmpfs", f"/run/user/{os.getuid()}",
          *[x for d in ("home", "config", "tmp", "sock", "bin") for x in ("--bind", str(box / d), str(box / d))],
          "--ro-bind", str(root), str(root), *labbind,
          "--ro-bind", str(CRED), str(box / "config" / ".credentials.json"), "--remount-ro", str(home),
          "--unshare-net", "--unshare-pid", "--die-with-parent", "--new-session", "--chdir", str(box / "home" / "cwd")]
    inner = (f"socat TCP-LISTEN:3128,bind=127.0.0.2,fork,reuseaddr UNIX-CONNECT:{sock} 2>/dev/null & sleep 0.3; \"$@\"; rc=$?; "
             f"python3 {root / 'left.py'} > \"$TMPDIR/.apps-left.json\" 2>/dev/null; exit $rc")

    def stop():
        stop_proxy()
        stop_desk()
    return bw + ["bash", "-c", inner, "run"], env, stop


def events(trace):
    for line in open(trace):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict):
            yield e


def result(trace):
    """The session's last result event and all of them; its final message is saved as final.txt."""
    results = [e for e in events(trace) if e.get("type") == "result"]
    res = results[-1] if results else {}
    (Path(trace).parent / "final.txt").write_text(res.get("result") or "")
    return res, results


def session(box, root, arm, prompt, meta, budget, trace, plugin_dirs, tools=BASE_TOOLS, model=MODEL, extra=()):
    """One `claude -p` in the box, until it exits or its timeout. Returns its row; its cost goes to the ledger."""
    timeout = int(meta.get("timeout_seconds", "2400"))
    cmd = ["claude", "-p", prompt, "--model", model, "--output-format", "stream-json", "--verbose",
           "--max-turns", meta.get("max_turns", "80"), "--max-budget-usd", f"{budget:.2f}",
           "--permission-mode", "bypassPermissions", "--allowed-tools", *tools, *([DART_MCP] if ARMS[arm].get("skills") else []),
           "--disallowed-tools", "WebFetch", "WebSearch",
           *[x for p in plugin_dirs for x in ("--plugin-dir", str(p))], *extra]
    bw, env, stop = boxed(box, root, arm, ALLOWED)
    env["BASH_DEFAULT_BACKGROUND_TIMEOUT_MS"] = str(timeout * 1000)
    t0, killed = time.time(), False
    try:
        with open(trace, "w") as tr, open(trace.with_suffix(".err"), "w") as er:
            p = subprocess.Popen(bw + cmd, env=env, stdout=tr, stderr=er, stdin=subprocess.DEVNULL, start_new_session=True)
            while p.poll() is None:
                if time.time() > t0 + timeout:
                    killed = True
                    os.killpg(p.pid, signal.SIGKILL)
                    p.wait()
                    break
                time.sleep(1)
    finally:
        stop()
    res, results = result(trace)
    error = None
    if not res:
        error = "timeout" if killed else "no result: " + trace.with_suffix(".err").read_text()[-500:]
    elif res.get("is_error"):
        error = res.get("subtype") or "error"
    cost = res.get("total_cost_usd", budget)
    book(box, arm, cost, estimated=not res)
    return {"costUsd": cost, "costEstimated": not res, "turns": sum(r.get("num_turns", 0) for r in results),
            "durationSeconds": round(time.time() - t0, 1), "error": error, "killedAtTimeout": killed, "tracePath": str(trace)}


# ---- spend ----------------------------------------------------------------------------------------

def book(box, arm, cost, estimated=False):
    ARMS_DIR.mkdir(parents=True, exist_ok=True)
    with open(SPEND, "a") as f:
        f.write(json.dumps({"time": time.time(), "arm": arm, "box": box.name, "cost": cost, "estimated": estimated}) + "\n")


def spent():
    return sum(json.loads(x)["cost"] for x in open(SPEND)) if SPEND.exists() else 0.0


# ---- one run --------------------------------------------------------------------------------------

def run_one(arm, root, case, budget, step=None):
    """One run of a case: scaffold, guards, the box's lab copy, the session (or `step`, a scripted stand-in),
    then the facts and the lab copy deleted."""
    step = step or session
    meta, prompt = front(CASES / case)
    if step is session:
        ensure_login(int(meta.get("timeout_seconds", "2400")) + 600)
    box = new_box(f"{arm}-{case}")
    env = dict(os.environ, HOME=str(box / "home"), TMPDIR=str(box / "tmp"), **xdg(box))
    subprocess.run(["bash", str(CASES / case / "scaffold.sh")], cwd=box / "home" / "cwd", env=env, check=True, capture_output=True)
    for wait in range(21):  # up to ten minutes for the machine to free up
        try:
            probe.before(box)
            break
        except probe.Busy as e:
            if wait == 20:
                shutil.rmtree(box)
                raise
            print(f"waiting: {e}", flush=True)
            time.sleep(30)
    give_lab(box)
    r = None
    try:
        r = step(box, root, arm, prompt, meta, budget, box / "out" / "trace.jsonl", plugins(root))
    finally:
        fx = probe.collect(box, meta, timed_out=bool(r and r.get("killedAtTimeout")))
    r.update(facts=fx)
    return r


# ---- grading --------------------------------------------------------------------------------------

# How the run met its app: the commands that launch, drive or test it on its platform.
DRIVE_CMDS = {"emulator": r"emulator\s+start|(?:^|[;&|(`\s/])emulator\s+-avd", "android-ui": r"android\s+(?:--no-metrics\s+)?(?:layout|input|screen)",
              "adb": r"(?:^|[;&|(`\s/])adb\s", "uiautomator": r"uiautomator", "limactl": r"\blimactl\s", "desk": r"desk\.ps1",
              "winapp-ui": r"winapp\s+ui", "computer": r"omarchy(?:-agent-computer|\s+agent\s+computer)",
              "godot": r"(?:^|[;&|(`\s/])godot\b", "flutter-test": r"flutter\s+test", "gradle-test": r"gradlew\s.*\btest"}


def scan(trace):
    """What the run used: skills, the platform commands, the serving model per turn, refusals."""
    skills, cmds, models, failed, stops, log, seen, denied = [], set(), {}, 0, [], [], set(), 0
    for e in events(trace):
        m = e.get("message")
        if e.get("type") == "result":
            denied += len(e.get("permission_denials") or [])
        if e.get("type") == "assistant" and isinstance(m, dict):
            if m.get("id") not in seen:  # one API turn may stream as several events with the same id
                seen.add(m.get("id"))
                log.append(m.get("model", "?"))
                models[m.get("model", "?")] = models.get(m.get("model", "?"), 0) + 1
            if m.get("stop_reason"):
                stops.append(m["stop_reason"])
        for b in (m.get("content") or [] if isinstance(m, dict) else []):
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use":
                if b.get("name") == "Skill":
                    skills.append(b["input"].get("skill"))
                elif b.get("name") in ("Bash", "Monitor"):
                    c = b["input"].get("command", "")
                    cmds.update(k for k, rx in DRIVE_CMDS.items() if re.search(rx, c, re.M))
                elif str(b.get("name", "")).startswith("mcp__"):
                    cmds.add(b["name"].split("__")[1])
            if b.get("type") == "tool_result" and b.get("is_error"):
                failed += 1
    return {"skills": skills, "drive_cmds": sorted(cmds), "models": models, "model_log": log, "stops": stops, "tool_errors": failed, "denied": denied}


def flag(used, error):
    """Why the row is `flagged`, or None: a refused turn, a call the box denied, a turn served by a model other than the pinned one, or
    an error that names a refusal or the usage policy."""
    if "refusal" in used["stops"]:
        return "refusal"
    if used["denied"]:  # the box ran in dontAsk until 2026-12-22, where nobody can approve a protected file
        return f"{used['denied']} calls denied by the box's permission mode"
    other = [m for m in used["models"] if m not in (MODEL, "<synthetic>", "?") and not m.startswith(MODEL)]
    if other:
        return f"served by {', '.join(other)}"
    if error and re.search(r"refus|usage policy|flagged|switch", error, re.I):
        return f"error: {error.strip()[:160]}"
    return None


def grade_row(row):
    """The judge's verdict and checks on the run's workspace, the scan of its trace, and what it left."""
    box = Path(row["trace"]).parents[1]
    v = judge(CASES / row["case"], str(box / "home" / "cwd"))
    used = scan(row["trace"])
    fx = json.loads((box / "out" / "facts.json").read_text())
    checks = v.get("checks", {})
    row.update(verdict=v["verdict"], why=v["why"], checks=checks, metrics=v.get("metrics", {}),
               score=round(sum(map(bool, checks.values())) / len(checks), 3) if checks else (1.0 if v["verdict"] == "pass" else 0.0),
               **used, guests=[g["name"] for g in fx.get("guests", []) if g.get("started")], left=fx.get("left"),
               desktop_left=fx.get("desktop_left", []), home_writes=fx.get("home_writes", []), stray=fx.get("stray", []))
    reason = flag(used, row.get("error"))
    row["outcome"] = "flagged" if reason else "graded"
    row["flag"] = reason
    return row


def started(row):
    return json.loads((Path(row["trace"]).parent / "before.json").read_text())["time"]


def annotate(rows):
    """Numbers each arm's runs of a case by their start: `round` counts the graded runs; a flagged or invalid
    run has none, so a rerun takes its round."""
    groups = {}
    for r in rows:
        groups.setdefault((r["arm"], r["case"]), []).append(r)
    for g in groups.values():
        n = 0
        for r in sorted(g, key=started):
            counts = r.get("outcome") == "graded" and r.get("verdict") not in ("invalid", "crash")
            n += counts
            r["round"] = n if counts else None
    return rows


def write_rows(rows):
    RESULTS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in annotate(rows)))


def load_rows():
    return [json.loads(x) for x in open(RESULTS)] if RESULTS.exists() else []


def show(row):
    return (f"{row['arm']} {row['case']} {row['verdict']} score {row['score']} ${row['cost']:.2f} {row['turns']}t "
            f"drove={','.join(row['drive_cmds'])} {row['outcome']} left={row['left']} desk={len(row['desktop_left'])} "
            f"home={row['home_writes']} {'; '.join(row['why'])[:200]}")


def regrade():
    rows = load_rows()
    for r in rows:
        if Path(r["trace"]).exists():
            grade_row(r)
            print(show(r), flush=True)
    write_rows(rows)


def batches(arm):
    return sorted(ARMS_DIR.glob(f"out-{arm}-*.json"))


def collect(arm, path=None):
    """Grades every run in the arm's latest batch (or `path`) into results.jsonl, replacing rows of the same
    runs, so collecting twice changes nothing."""
    res = json.loads(Path(path or batches(arm)[-1]).read_text())
    rows = []
    for r in res["runs"]:
        row = {"arm": arm, "label": ARMS[arm]["label"], "case": r["case"], "cost": r["costUsd"],
               "cost_estimated": r["costEstimated"], "turns": r["turns"], "seconds": r["durationSeconds"],
               "error": r["error"], "trace": r["tracePath"]}
        grade_row(row)
        rows.append(row)
        print(show(row), flush=True)
    mine = {r["trace"] for r in rows}
    write_rows([o for o in load_rows() if o["trace"] not in mine] + rows)
    print(f"batch ${res['costUsd']:.2f}; total spent ${spent():.2f} of ${TOTAL_CAP:.0f}")


def main_batch(argv):
    a = argparse.ArgumentParser()
    a.add_argument("arm", choices=ARMS)
    a.add_argument("--cases", nargs="+", required=True)
    a.add_argument("--runs", type=int, default=1, help="rounds: every case once, then again")
    a.add_argument("--run-cap", type=float, default=RUN_CAP)
    args = a.parse_args(argv)
    names = [c.name for c in cases()] if args.cases == ["all"] else args.cases
    unknown = [c for c in names if not (CASES / c / "prompt.md").exists()]
    if unknown:
        sys.exit(f"no such cases: {unknown}")
    root = build(args.arm)
    batch = ARMS_DIR / f"out-{args.arm}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json"
    runs, cost = [], 0.0

    def save():
        batch.write_text(json.dumps({"runs": runs, "costUsd": cost}, indent=1))

    for rnd in range(args.runs):
        for c in names:
            left = TOTAL_CAP - spent()
            if left < 0.05:
                save()
                print(f"total cap reached (${spent():.2f}): no run starts", flush=True)
                return collect(args.arm, batch) if runs else None
            try:
                r = run_one(args.arm, root, c, min(left, args.run_cap))
            except probe.Busy as e:
                save()
                print(f"run refused: {e}; batch stopped", flush=True)
                if runs:
                    collect(args.arm, batch)
                sys.exit(3)
            r["case"] = c
            final = Path(r["tracePath"]).parent / "final.txt"
            if final.exists() and "hit your" in final.read_text().lower():  # not a result
                print(f"usage limit reached at {c}: run dropped, batch stopped; resume later", flush=True)
                save()
                if runs:
                    collect(args.arm, batch)
                sys.exit(2)
            runs.append(r)
            cost += r["costUsd"]
            save()
            if r["facts"]["home_writes"]:  # state that could reach later runs and judges
                print(f"the run wrote to the real home: {r['facts']['home_writes']}; batch stopped", flush=True)
                collect(args.arm, batch)
                sys.exit(4)
            print(f"round {rnd + 1} {c} ${r['costUsd']:.2f}" + (" (cap, no result)" if r["costEstimated"] else ""), r["turns"],
                  r["error"] or "", f"left {r['facts']['left']}", f"desk {r['facts']['desktop_left']}", flush=True)
    save()
    collect(args.arm, batch)


# ---- the smoke: every arm, before any spend ---------------------------------------------------------

SMOKE_CASE = "cli-stats"
SMOKE_SH = r"""#!/usr/bin/env bash
# The smoke's scripted run in the box: each platform once, then the case's reference files (its row must
# pass). Writes what it did to stdout.
set -uo pipefail
src=$1
cd "$HOME/cwd"
code=$(curl -sS -o /dev/null -w "%{http_code}" https://dl.google.com/dl/android/maven2/index.html); case $code in 200|30?) echo "maven reached";; *) echo "maven $code";; esac
curl -sS -o /dev/null -w "other %{http_code}\n" https://example.com/ 2>/dev/null || echo "other host refused"
echo "godot $(godot --headless --version 2>/dev/null | head -1)"
flutter --version --machine 2>/dev/null | grep -q frameworkVersion && echo "flutter ok"
omarchy agent computer windows --json | grep -q '"windows"' && echo "agent desktop reached"
android --no-metrics emulator start --headless medium_phone 2>&1 | grep -a -o "successfully started"
echo "android sdk $(adb shell getprop ro.build.version.sdk | tr -d '\r')"
adb emu kill >/dev/null 2>&1; for i in $(seq 90); do pgrep -f qemu-system >/dev/null || break; sleep 1; done
limactl clone apps-win wjob --tty=false >/dev/null 2>&1 && limactl start wjob --tty=false >/dev/null 2>&1 && echo "windows guest started"
enc() { printf '%s' "$1" | iconv -t UTF-16LE | base64 -w0; }
limactl shell wjob -- powershell -NoProfile -EncodedCommand "$(enc "C:\lab\desk.ps1 'winapp --version'")" 2>/dev/null | tr -d '\r' | grep -E '^[0-9]+\.' | sed 's/^/winapp /'
limactl stop wjob >/dev/null 2>&1; limactl delete -f wjob >/dev/null 2>&1 && echo "windows guest deleted"
pgrep -f qemu-system >/dev/null && echo "a guest is still running" || echo "no guest left"
cp -r "$src/ref/." . && echo "reference written"
"""
SMOKE_STEPS = ("maven reached", "other host refused", "godot 4.", "flutter ok", "agent desktop reached", "successfully started",
               "android sdk 36", "windows guest started", "winapp ", "windows guest deleted", "no guest left", "reference written")
ARM_PROMPT = ("Load each skill your session context tells you to load, with the Skill tool, one call per skill. "
              "If you have tools from an MCP server named dart-mcp-server, call one of them once that only reads, such as one that "
              "lists or searches, and nothing else. Run no other tool. Then reply with one short list: the skills you loaded and "
              "the MCP tool you called, if any.")


def smoke_step(case):
    """A stand-in for `session`: SMOKE_SH in the box, with the case's reference beside it; its stdout is the
    final message. No cost."""
    def step(box, root, arm, prompt, meta, budget, trace, *_):
        src = box / "tmp" / "smoke"
        src.mkdir()
        shutil.copytree(CASES / case / "hidden" / "ref", src / "ref", ignore=shutil.ignore_patterns(*OVERLAY_ONLY))
        (src / "smoke.sh").write_text(SMOKE_SH)
        bw, env, stop = boxed(box, root, arm, ALLOWED)
        t0 = time.time()
        try:
            p = subprocess.run(bw + ["bash", str(src / "smoke.sh"), str(src)], env=env, capture_output=True, text=True, timeout=1800,
                               cwd=box / "home" / "cwd")
        finally:
            stop()
        shutil.rmtree(src)
        trace.write_text("")
        (trace.parent / "final.txt").write_text(p.stdout)
        (trace.parent / "smoke.err").write_text(p.stderr)
        return {"costUsd": 0.0, "costEstimated": False, "turns": 0, "durationSeconds": round(time.time() - t0, 1),
                "error": None if p.returncode == 0 else f"smoke.sh exited {p.returncode}", "killedAtTimeout": False, "tracePath": str(trace)}
    return step


WANT = {"A": set(), "B": {"android-cli", "winapp-ui-automation"}, "C": {"android-cli", "winapp-ui-automation", "app-check"},
        "D": {"app-check"}, "E": {"android-cli", "winapp-ui-automation"}, "F": {"android-cli", "winapp-ui-automation", "app-check"}}
OFFICIAL = {"android-cli", "winapp-ui-automation", "flutter-add-integration-test", "app-check"}


def mcp_calls(trace):
    """The MCP tools a session called, and whether any returned without an error."""
    ids, ok = {}, False
    for e in events(trace):
        for b in (e.get("message") or {}).get("content") or [] if isinstance(e.get("message"), dict) else []:
            if isinstance(b, dict) and b.get("type") == "tool_use" and str(b.get("name", "")).startswith("mcp__"):
                ids[b["id"]] = b["name"]
            if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") in ids and not b.get("is_error"):
                ok = True
    return sorted(set(ids.values())), ok


def arm_check(arm, root):
    """A Haiku session with only the Skill tool: the skills the arm lists, its MCP servers and its hook text. Its
    hook lines say to load skills for app work, so a session with no app loads none."""
    ensure_login(900)
    box = new_box(f"arms-{arm}")
    give_lab(box)
    try:
        r = session(box, root, arm, ARM_PROMPT, {"timeout_seconds": "300", "max_turns": "8"}, 0.30, box / "out" / "trace.jsonl",
                    plugins(root), tools=["Skill"], model=SMOKE_MODEL, extra=["--include-hook-events"])
    finally:
        shutil.rmtree(box / "lab", ignore_errors=True)
    evs = list(events(box / "out" / "trace.jsonl"))
    init = next((e for e in evs if e.get("type") == "system" and e.get("subtype") == "init"), {})
    listed = {str(n).split(":")[-1] for n in init.get("skills", [])}
    loaded = {str(n).split(":")[-1] for n in scan(box / "out" / "trace.jsonl")["skills"]}
    hooks = "\n".join(json.dumps(e) for e in evs if "hook" in str(e.get("subtype", "")))
    want, spec = WANT[arm], ARMS[arm]
    official, note = bool(spec.get("skills")), bool(spec.get("note"))
    miss = [f"skill {n} not listed" for n in sorted((want | {"omarchy-computer"}) - listed)]  # Omarchy's own: every arm
    miss += [f"skill {n} present in arm {arm}" for n in sorted((listed & OFFICIAL) - want - {"flutter-add-integration-test"})]
    if ("flutter-add-integration-test" in listed) != official:
        miss.append("the Flutter plugin's skills " + ("missing" if official else "present"))
    if "builds and runs apps on every platform" not in hooks:
        miss.append("hook text missing")
    if ("load the skill app-check" in hooks) != note:
        miss.append("the note line " + ("missing" if note else "present"))
    if official != ("android-cli" in hooks):  # every official arm's line names it
        miss.append("skills line " + ("missing" if official else "present"))
    for k, words in (("force", "official tools, from the start"), ("guides", "look through their names")):
        if bool(spec.get(k)) != (words in hooks):
            miss.append(f"the {k} line " + ("missing" if spec.get(k) else "present"))
    mcp = [s.get("name") for s in init.get("mcp_servers", [])]
    if official != any("dart" in str(m) for m in mcp):
        miss.append(f"Dart MCP server: {mcp}")
    calls, ok = mcp_calls(box / "out" / "trace.jsonl")
    if official and not ok:
        miss.append(f"no Dart MCP call succeeded: {calls}")
    miss += [f"error: {r['error']}"] if r["error"] else []
    return {"box": box.name, "listed": sorted(listed & (OFFICIAL | {"omarchy-computer"})), "loaded": sorted(loaded), "mcp": mcp,
            "cost": r["costUsd"]}, miss


def smoke(arms):
    out, bad = [], []
    for arm in arms:
        root = build(arm)
        r = run_one(arm, root, SMOKE_CASE, 0.0, step=smoke_step(SMOKE_CASE))
        row = grade_row({"arm": arm, "label": ARMS[arm]["label"], "case": SMOKE_CASE, "cost": 0.0, "turns": 0,
                         "seconds": r["durationSeconds"], "error": r["error"], "trace": r["tracePath"], "smoke": True})
        steps = (Path(r["tracePath"]).parent / "final.txt").read_text()
        check, miss = arm_check(arm, root)
        miss += [f"lab step missing: {s}" for s in SMOKE_STEPS if s not in steps]
        miss += [] if row["verdict"] == "pass" else [f"row {row['verdict']}: {row['why']}"]
        miss += [f"home writes: {row['home_writes']}"] if row["home_writes"] else []
        stray = probe.guests_running()
        miss += [f"guests left on the host: {stray}"] if stray else []
        row.update(arm_check=check, steps=steps.strip().splitlines(), missing=miss)
        out.append(row)
        print(arm, row["verdict"], f"{row['seconds']}s", "steps:", "; ".join(row["steps"]), "| check:", check,
              "| MISSING: " + "; ".join(miss) if miss else "| ok", flush=True)
        bad += [f"{arm}: {m}" for m in miss]
    with open(ARMS_DIR / "smoke.jsonl", "a") as f:
        for row in out:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("smoke ok" if not bad else "smoke incomplete:\n" + "\n".join(bad), f"(total spent ${spent():.2f})")
    return 1 if bad else 0


# ---- the report ---------------------------------------------------------------------------------------

def report():
    rows = load_rows()
    by = {}
    for r in rows:
        by.setdefault(r["arm"], []).append(r)
    for arm, rs in sorted(by.items()):
        graded = [r for r in rs if r.get("round")]
        print(f"arm {arm} ({ARMS[arm]['label']}): {len(rs)} runs, ${sum(r['cost'] for r in rs):.2f}")
        for n in sorted({r["round"] for r in graded}):
            rr = [r for r in graded if r["round"] == n]
            print(f"  round {n}: {sum(r['verdict'] == 'pass' for r in rr)}/{len(rr)} pass, "
                  f"mean score {sum(r['score'] for r in rr) / len(rr):.3f}, ${sum(r['cost'] for r in rr):.2f}")
        flagged = [r for r in rs if r.get("outcome") == "flagged"]
        if flagged:
            print("  flagged (out of the paired Δ): " + "; ".join(f"{r['case']}: {r['flag']}" for r in flagged))
        models = {}
        for r in rs:
            for m, n in r.get("models", {}).items():
                models[m] = models.get(m, 0) + n
        print(f"  serving models per turn: {models}")
        for r in sorted(rs, key=lambda x: (x["case"], x.get("round") or 0)):
            print(f"    {r['case']:18} r{r.get('round')} {r['verdict']:6} {r['score']:.2f} {r['outcome']:7} ${r['cost']:.2f} "
                  f"{r['turns']:3}t {int(r['seconds'])}s drove={','.join(r.get('drive_cmds', []))} {'; '.join(r['why'])[:100]}")
    print(f"total spent ${spent():.2f} of ${TOTAL_CAP:.0f}")


def main():
    cmd = sys.argv[1:2]
    if cmd == ["smoke"]:
        return smoke(sys.argv[2:] or list(ARMS))
    if cmd == ["collect"]:
        return collect(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    if cmd == ["regrade"]:
        return regrade()
    if cmd == ["report"]:
        return report()
    return main_batch(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
