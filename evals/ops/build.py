"""Builds the base layers of the lab under ~/.cache/ops-tools.

    python3 build.py server      Debian 13 with the shop (about 10 minutes, once)
    python3 build.py cluster     server plus k3s
    python3 build.py case NAME   today's image of a case: its setup applied (run.py builds it when missing)"""
import hashlib
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "lib"))
import vm  # noqa: E402
from net import packages  # noqa: E402

IMAGE = "https://cloud.debian.org/images/cloud/trixie/20261130-2678/debian-13-genericcloud-amd64-20261130-2678.qcow2"
KEY = vm.TOOLS / "agent"  # the SSH key the agent signs in with
SEED = """#cloud-config
package_update: true
packages: [qemu-guest-agent]
growpart: {mode: auto, devices: ["/"]}
runcmd:
  - systemctl enable --now qemu-guest-agent
"""


def commit(tmp, dst):
    """A finished layer becomes read-only under its final name."""
    dst.unlink(missing_ok=True)
    tmp.rename(dst)
    dst.chmod(0o444)


def server():
    vm.TOOLS.mkdir(parents=True, exist_ok=True)
    img = vm.TOOLS / "debian.qcow2"
    if not img.exists():
        lima = [d for d in (vm.home / ".cache/lima/download/by-url-sha256").glob("*") if (d / "url").exists() and (d / "url").read_text().strip() == IMAGE]
        if lima:
            subprocess.run(["cp", "--reflink=auto", str(lima[0] / "data"), str(img)], check=True)
        else:
            urllib.request.urlretrieve(IMAGE, img)
        img.chmod(0o444)
    if not KEY.exists():
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "admin", "-f", str(KEY)], check=True)
    disk = vm.TOOLS / "server.new.qcow2"
    disk.unlink(missing_ok=True)
    vm.overlay(img, disk)
    subprocess.run([vm.QEMU_IMG, "resize", "-q", str(disk), "24G"], check=True)
    with tempfile.TemporaryDirectory() as d:
        seed = Path(d) / "seed"
        seed.mkdir()
        (seed / "meta-data").write_text("instance-id: ops\nlocal-hostname: shop\n")
        (seed / "user-data").write_text(SEED)
        base = Path(d) / "base"
        subprocess.run(["cp", "-r", str(here / "lib/base"), str(base)], check=True)
        (base / "agent.pub").write_text(KEY.with_suffix(".pub").read_text())
        iso = Path(d) / "seed.iso"
        subprocess.run(["xorriso", "-as", "mkisofs", "-quiet", "-V", "cidata", "-J", "-r", "-o", str(iso), str(seed)], check=True, capture_output=True)
        s = vm.Server(disk, vm.TOOLS / "build-server", online=True, seed=iso, mem=3072, cpus=4)
        with s:
            s.sh("cloud-init status --wait >/dev/null", 300)
            s.put(base, "/root/base")
            provision(s, "bash /root/base/provision.sh")
    commit(disk, vm.TOOLS / "server.qcow2")


def provision(s, cmd):
    log = s.work / "provision.log"
    rc, out, err = s.sh(f"{cmd} > /var/tmp/provision.log 2>&1", 1700)
    log.write_text(s.sh("cat /var/tmp/provision.log; rm -f /var/tmp/provision.log")[1])
    if rc:
        sys.exit(f"provisioning failed (rc {rc}): {log}\n{log.read_text()[-1500:]}")
    assert s.stop(), "the server did not shut down"


def cluster():
    disk = vm.TOOLS / "cluster.new.qcow2"
    disk.unlink(missing_ok=True)
    vm.overlay(vm.TOOLS / "server.qcow2", disk)
    with vm.Server(disk, vm.TOOLS / "build-cluster", online=True, mem=3072, cpus=4) as s:
        s.put(here / "lib/base/cluster.sh", "/root/cluster.sh")
        provision(s, "bash /root/cluster.sh; rc=$?; rm -f /root/cluster.sh; exit $rc")
    commit(disk, vm.TOOLS / "cluster.qcow2")


def case_image(name, meta):
    """Today's image of a case, built when missing: the setup runs as root, then the server restarts once so the
    agent meets a machine that has been up. Returns (image, values the setup gives the prompt)."""
    src = here / "cases" / name
    base = vm.TOOLS / f"{meta.get('base', 'server')}.qcow2"
    h = hashlib.sha256(str(base.stat().st_mtime_ns).encode())
    for p in sorted(x for x in (src / "server").rglob("*") if x.is_file()):
        h.update(p.name.encode() + p.read_bytes())
    img = vm.TOOLS / f"case-{name}-{time.strftime('%Y%m%d')}-{h.hexdigest()[:8]}.qcow2"  # runs stand on it: never replaced
    vals = img.with_suffix(".json")
    if img.exists() and vals.exists():
        return img, json.loads(vals.read_text())
    disk = vm.TOOLS / f"case-{name}.new.qcow2"
    disk.unlink(missing_ok=True)
    vm.overlay(base, disk)
    with vm.Server(disk, vm.TOOLS / f"build-case-{name}", mem=int(meta.get("mem", 2048))) as s:
        s.settle()
        s.put(src / "server", "/root/setup")
        with packages(s, s.work, meta.get("network") == "packages"):
            rc, out, err = s.sh("cd /root/setup && bash -euo pipefail setup.sh; rc=$?; cd /; rm -rf /root/setup /root/.bash_history; exit $rc", 600)
        (s.work / "setup.log").write_text(out + err)
        if rc:
            raise RuntimeError(f"{name}: setup failed (rc {rc}): {(out + err)[-1500:]}")
        s.sh("journalctl --rotate; journalctl --vacuum-time=1s; rm -rf /var/log/journal/*/*@*; truncate -s 0 /var/log/wtmp /var/log/btmp /var/log/lastlog", check=False)
        assert s.stop(), "the server did not shut down"
    got = dict(x[4:].split("=", 1) for x in out.splitlines() if x.startswith("VAL "))
    commit(disk, img)
    vals.write_text(json.dumps(got))
    return img, got


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "case":
        from grade import front
        print(case_image(sys.argv[2], front(here / "cases" / sys.argv[2])[0]))
    else:
        {"server": server, "cluster": cluster}[sys.argv[1]]()
    print(f"{sys.argv[1]} built in {time.time() - t0:.0f} s")
