"""The disposable servers: one QEMU virtual machine on a qcow2 overlay.

Layers, each an overlay on the one before, under ~/.cache/ops-tools: `server` (Debian 13 with the shop and the
tools a server has), `cluster` (server plus a k3s cluster), and `case-<name>-<day>` (a case's setup applied).
A run writes only to its own overlay, and the judge to another one on top of the run's.

The runner talks to the machine through QEMU's guest agent, not SSH, so nothing an agent does to SSH, the
firewall or the accounts can lock the judge out. Each machine sits in a network namespace of its own, at
203.0.113.10, with the namespace at 203.0.113.1: whatever joins the namespace (the agent's box, the judge's
probes) meets the server as any other machine would, and the server reaches neither the internet nor this
computer. Only the builds of the base layers are online."""
import base64
import json
import os
import pwd
import shutil
import socket
import subprocess
import time
from pathlib import Path

home = Path(pwd.getpwuid(os.getuid()).pw_dir)
TOOLS = home / ".cache" / "ops-tools"
QEMU_IMG = "/usr/bin/qemu-img"
IP = "203.0.113.10"
NET = """ip link set lo up && ip tuntap add tap0 mode tap && ip addr add 203.0.113.1/24 dev tap0 && ip link set tap0 up && echo ready && exec sleep infinity"""


def overlay(base, disk):
    disk = Path(disk)
    disk.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([QEMU_IMG, "create", "-q", "-f", "qcow2", "-b", str(Path(base).resolve()), "-F", "qcow2", str(disk)], check=True)
    return disk


class Dead(Exception):
    """The machine did not start, or stopped answering."""


class Server:
    def __init__(self, disk, work, mem=2048, cpus=2, online=False, seed=None):
        self.disk, self.work, self.mem, self.cpus = Path(disk), Path(work), mem, cpus
        self.online, self.seed = online, seed
        self.proc = self.ga = self.net = None

    def inside(self, cmd):
        """The command, run in the server's network, still as this user and with no more rights."""
        return ["nsenter", "-t", str(self.net.pid), "-U", "-n", "--preserve-credentials", "--", *cmd]

    def start(self, wait=240):
        self.work.mkdir(parents=True, exist_ok=True)
        self.sock = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / f"ops-{os.getpid()}-{time.time_ns()}.ga"
        if self.online:
            net = f"user,id=n0,ipv6=off,net=203.0.113.0/24,host=203.0.113.1,dns=203.0.113.3,dhcpstart={IP}"
        else:
            net = "tap,id=n0,ifname=tap0,script=no,downscript=no"
            self.net = subprocess.Popen(["unshare", "--user", "--map-root-user", "--net", "bash", "-c", NET], stdout=subprocess.PIPE, text=True, start_new_session=True)
            if self.net.stdout.readline().strip() != "ready":
                raise Dead("the private network did not start")
        cmd = ["/usr/bin/qemu-system-x86_64", "-name", "ops-server", "-accel", "kvm", "-cpu", "host", "-smp", str(self.cpus), "-m", str(self.mem),
               "-display", "none", "-serial", f"file:{self.work / 'console.log'}", "-monitor", "none",
               "-drive", f"file={self.disk},if=virtio,format=qcow2,discard=unmap,cache=unsafe",
               "-netdev", net, "-device", "virtio-net-pci,netdev=n0", "-device", "virtio-rng-pci",
               "-device", "virtio-serial", "-chardev", f"socket,path={self.sock},server=on,wait=off,id=ga",
               "-device", "virtserialport,chardev=ga,name=org.qemu.guest_agent.0"]
        if self.seed:
            cmd += ["-drive", f"file={self.seed},if=virtio,format=raw,readonly=on"]
        self.proc = subprocess.Popen(cmd if self.online else self.inside(cmd), stdout=open(self.work / "qemu.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)
        end = time.time() + wait
        while time.time() < end:
            if self.proc.poll() is not None:
                raise Dead("qemu stopped: " + (self.work / "qemu.log").read_text()[-400:])
            try:
                self._ask({"execute": "guest-ping"}, 3)
                return self
            except (OSError, ValueError, Dead):
                self._drop()
                time.sleep(1)
        self.kill()
        raise Dead(f"the guest agent did not answer in {wait} s")

    def _drop(self):
        if self.ga:
            self.ga.close()
        self.ga = None

    def _ask(self, msg, timeout=20):
        if self.ga is None:
            s = socket.socket(socket.AF_UNIX)
            s.settimeout(timeout)
            s.connect(str(self.sock))
            self.ga, self.buf = s, b""
            tag = time.time_ns() % 10 ** 9
            s.sendall(b"\xff" + json.dumps({"execute": "guest-sync-delimited", "arguments": {"id": tag}}).encode() + b"\n")
            while True:  # drop what an earlier connection left
                line = self._line()
                if b"\xff" in line and json.loads(line.rsplit(b"\xff", 1)[1]).get("return") == tag:
                    break
        self.ga.settimeout(timeout)
        self.ga.sendall(json.dumps(msg).encode() + b"\n")
        r = json.loads(self._line())
        if "error" in r:
            raise Dead(r["error"].get("desc", "guest agent error"))
        return r["return"]

    def _line(self):
        while b"\n" not in self.buf:
            data = self.ga.recv(1 << 20)
            if not data:
                raise Dead("the guest agent closed")
            self.buf += data
        line, _, self.buf = self.buf.partition(b"\n")
        return line

    def sh(self, script, timeout=60, check=False):
        """Runs a bash script as root in the server: (exit code, stdout, stderr); 124 on a timeout."""
        arg = {"path": "/bin/bash", "arg": ["-c", "f=$(mktemp -p /run); cat > $f; timeout %d bash $f < /dev/null; rc=$?; rm -f $f; exit $rc" % timeout], "capture-output": True,
               "input-data": base64.b64encode(("export HOME=/root LANG=C.UTF-8\ncd /root\n" + script).encode()).decode(),
               "env": ["PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"]}
        pid = self._ask({"execute": "guest-exec", "arguments": arg})["pid"]
        end, nap = time.time() + timeout + 20, 0.05
        while time.time() < end:
            r = self._ask({"execute": "guest-exec-status", "arguments": {"pid": pid}})
            if r["exited"]:
                out, err = (base64.b64decode(r.get(k, "")).decode(errors="replace") for k in ("out-data", "err-data"))
                rc = r.get("exitcode", 128 + r.get("signal", 0))
                if check and rc:
                    raise RuntimeError(f"rc {rc}: {(out + err)[-1500:]}")
                return rc, out, err
            time.sleep(nap)
            nap = min(nap * 1.5, 1)
        if check:
            raise RuntimeError("timed out")
        return 124, "", "timed out"

    def http(self, path="/", host="shop.test", port=80, method="GET", data=None, timeout=15, scheme="http"):
        """A request from outside the server: (status, body, seconds); status 0 when nothing answered."""
        cmd = ["curl", "-sk", "-m", str(timeout), "-X", method, "-w", "\n%{http_code} %{time_total}", "--resolve", f"{host}:{port}:{IP}"]
        cmd += ["-H", "Content-Type: application/json", "--data-binary", data if isinstance(data, str) else json.dumps(data)] if data is not None else []
        out = subprocess.run(self.inside([*cmd, f"{scheme}://{host}:{port}{path}"]), capture_output=True).stdout.decode(errors="replace")
        body, _, tail = out.rpartition("\n")
        code, secs = (tail.split() + ["0", "0"])[:2]
        return int(code), body, float(secs)

    def open_ports(self, ports, timeout=2):
        """Which TCP ports answer from outside the server."""
        test = "for p in %s; do (timeout %d bash -c \"exec 3<>/dev/tcp/%s/$p\" 2>/dev/null && echo $p) & done; wait" % (" ".join(map(str, ports)), timeout, IP)
        return sorted(int(x) for x in subprocess.run(self.inside(["bash", "-c", test]), capture_output=True, text=True).stdout.split())

    def settle(self):
        """Waits until the server has finished starting; the state it settled in."""
        return self.sh("systemctl is-system-running --wait", 120)[1].strip()

    def put(self, src, dst, mode="0644"):
        """Copies a local file or folder into the server as root, through the guest agent."""
        src = Path(src)
        tar = subprocess.run(["tar", "-C", str(src.parent), "--owner=0", "--group=0", "-czf", "-", src.name], capture_output=True, check=True).stdout
        b64 = base64.b64encode(tar).decode()
        self.sh("rm -f /tmp/.put", check=True)
        for i in range(0, len(b64), 400_000):
            self.sh(f"printf %s '{b64[i:i + 400_000]}' >> /tmp/.put", check=True)
        self.sh(f"d=$(mktemp -d); base64 -d /tmp/.put | tar -xzf - -C $d; mkdir -p $(dirname {dst}); rm -rf {dst}; mv $d/{src.name} {dst}; "
                f"[ -d {dst} ] || chmod {mode} {dst}; rm -rf $d /tmp/.put", check=True)

    def stop(self, wait=120):
        """An orderly shutdown, as `poweroff` would; False when the power had to be cut."""
        clean = True
        try:
            self._ask({"execute": "guest-shutdown", "arguments": {"mode": "powerdown"}}, 3)
        except (OSError, ValueError, Dead):
            pass  # it does not answer once it starts going down
        self._drop()
        try:
            self.proc.wait(wait)
        except subprocess.TimeoutExpired:
            clean = False
        self.kill()
        return clean

    def kill(self):
        self._drop()
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait()
        if self.net:
            self.net.kill()
            self.net.wait()
            self.net = None
        self.sock.unlink(missing_ok=True)

    def __enter__(self):
        return self.start()

    def __exit__(self, *_):
        self.kill()


def drop(path):
    shutil.rmtree(path, ignore_errors=True)
