"""What crosses the lab's walls: a CONNECT proxy with a list of hosts, for the agent's box and for the servers that need packages."""
import asyncio
import contextlib
import fnmatch
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

GATE = Path(__file__).with_name("gate.py")
PACKAGES = ["docker.io", "*.docker.io", "*.docker.com", "*.r2.cloudflarestorage.com", "ghcr.io", "*.githubusercontent.com", "gcr.io", "*.gcr.io", "storage.googleapis.com",
            "pypi.org", "files.pythonhosted.org", "registry.npmjs.org", "deb.debian.org", "security.debian.org", "*.alpinelinux.org",
            "registry.opentofu.org", "registry.terraform.io", "releases.hashicorp.com", "github.com"]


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
            w.close()
            return
        try:
            ur, uw = await asyncio.open_connection(host, int(port))
        except (OSError, ValueError):
            w.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            w.close()
            return
        w.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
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


@contextlib.contextmanager
def packages(server, work, wanted=True):
    """While it lasts, the server reaches the package registries (gate.py); with `wanted` false it does nothing."""
    if not wanted:
        yield
        return
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    sock = Path(f"/run/user/{os.getuid()}") / f"ops-gate-{time.time_ns()}.sock"
    stop = proxy(sock, work / "packages.log", [f"{h}:{p}" for h in PACKAGES for p in (443, 80)])
    subprocess.run(server.inside(["bash", "-c", "ip addr add 203.0.113.3/24 dev tap0; echo 0 > /proc/sys/net/ipv4/ip_unprivileged_port_start"]), check=True)
    gate = subprocess.Popen(server.inside([sys.executable, "-I", str(GATE), str(sock), *PACKAGES]), stdout=subprocess.PIPE, text=True)
    try:
        if gate.stdout.readline().strip() != "open":
            raise RuntimeError("the gate to the package registries did not open")
        yield
    finally:
        gate.kill()
        gate.wait()
        stop()
        sock.unlink(missing_ok=True)
