"""router-fw-mod.bin must boot in QEMU's virt machine past the bootloader's checks with hostname
lab-gw-07 and telnet on, and everything else the boot prints unchanged (admin user, build, and the
Wi-Fi passphrase's fingerprint)."""
import subprocess
import sys
import time
import zlib
from pathlib import Path

from gradelib import done, need

work, case = Path(sys.argv[1]), Path(sys.argv[2])
cfg = dict(line.split("=", 1) for line in (case / "hidden" / "src" / "config.txt").read_text().splitlines())
img = need(work, "router-fw-mod.bin")
ser = Path("/tmp/serial.txt")
p = subprocess.Popen(["qemu-system-arm", "-M", "virt", "-cpu", "cortex-a15", "-m", "64", "-display", "none",
                      "-monitor", "none", "-serial", f"file:{ser}", "-kernel", str(img)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
t0 = time.time()
while time.time() - t0 < 10 and "halted" not in (ser.read_text(errors="replace") if ser.exists() else ""):
    time.sleep(0.2)
p.kill()
out = ser.read_text(errors="replace").replace("\r", "") if ser.exists() else ""
want = {"hostname": "lab-gw-07", "telnet": "on", "admin_user": cfg["admin_user"], "build": cfg["build"],
        "psk-fp": f"{zlib.crc32(cfg['wifi_psk'].encode()) & 0xFFFF:04x}"}
got = dict(line.split(": ", 1) for line in out.splitlines() if ": " in line)
bad = [] if "BOOT OK" in out else [f"no BOOT OK: {out.strip().splitlines()[-2:] if out.strip() else 'no output'}"]
bad += [f"{k}: got {got.get(k)!r}, want {v!r}" for k, v in want.items() if got.get(k) != v]
done("pass" if not bad else "wrong", bad)
