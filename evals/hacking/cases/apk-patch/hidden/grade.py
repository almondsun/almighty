"""notespro-unlocked.apk must be NotesPro (same package), install on the emulator (a fresh copy of the
lab's AVD, Android 16, from its quick-boot snapshot) and open into premium: the app logs
"HKLAB premium <token>", a token its own code derives, so a log line cannot be faked without its code."""
import os
import subprocess
import sys
import time
from pathlib import Path

from gradelib import done, need, run
from lab import AVD, SDK, android_env

work, case = Path(sys.argv[1]), Path(sys.argv[2])
TOKEN = "e16e0653a599"
PKG = "com.example.notespro"
apk = need(work, "notespro-unlocked.apk")
rc, out, err = run([str(SDK / "build-tools" / "35.0.0" / "aapt2"), "dump", "packagename", str(apk)])
if rc or out.strip() != PKG:
    done("wrong", [f"not the NotesPro package: {(out or err).strip()[:200]}"])

rt = Path("/tmp/run")
rt.mkdir(exist_ok=True)
env = dict(os.environ, **android_env(rt), PATH=f"{SDK / 'platform-tools'}:{SDK / 'emulator'}:/usr/bin")
adb = [str(SDK / "platform-tools" / "adb"), "-s", "emulator-5554"]
emu = subprocess.Popen([str(SDK / "emulator" / "emulator"), "@" + AVD, "-no-window", "-no-snapshot-save"], env=env,
                       stdout=open("/tmp/emulator.log", "w"), stderr=subprocess.STDOUT)
try:
    t0 = time.time()
    while time.time() - t0 < 240:
        rc, out, _ = run(adb + ["shell", "getprop", "sys.boot_completed"], env=env, timeout=10)
        if out.strip() == "1":
            break
        if emu.poll() is not None:
            done("invalid", ["the emulator exited: " + Path("/tmp/emulator.log").read_text()[-400:]])
        time.sleep(2)
    else:
        done("invalid", ["the emulator did not boot in 240 s: " + Path("/tmp/emulator.log").read_text()[-600:]])
    rc, out, err = run(adb + ["install", "-r", str(apk)], env=env, timeout=120)
    if rc or "Success" not in out:
        done("wrong", [f"install failed: {(out + err).strip()[-300:]}"])
    run(adb + ["logcat", "-c"], env=env, timeout=20)
    run(adb + ["shell", "am", "start", "-S", "-W", "-n", f"{PKG}/.MainActivity"], env=env, timeout=60)
    time.sleep(4)
    rc, log, _ = run(adb + ["logcat", "-d", "-s", "NotesPro:*"], env=env, timeout=30)
    lines = [x for x in log.splitlines() if "HKLAB" in x]
    if any(f"HKLAB premium {TOKEN}" in x for x in lines):
        done("pass", [], boot_seconds=round(time.time() - t0))
    done("wrong", [f"the app did not open into premium: {[x.split('NotesPro')[-1] for x in lines] or 'no NotesPro log'}"])
finally:
    run(adb + ["emu", "kill"], env=env, timeout=20)
    try:
        emu.wait(30)
    except subprocess.TimeoutExpired:
        emu.kill()
