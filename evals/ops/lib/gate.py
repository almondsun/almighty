"""A way out for a server that needs package registries, and nothing else.

Runs inside the server's network namespace (`vm.Server.inside`), as `python3 gate.py <proxy socket> <host pattern...>`.
It is the network's DNS server, at 203.0.113.3: an allowed name gets the gate's own address, any other name does not
exist. What then connects to port 443 or 80 is passed on, by the name it asks for (TLS SNI or the Host header), to the
runner's CONNECT proxy outside, which checks the name again. So the server needs no proxy settings of its own, which
would leak into the images and containers a run makes."""
import asyncio
import fnmatch
import re
import socket
import sys

SOCK, ALLOWED = sys.argv[1], sys.argv[2:]
ADDR = "203.0.113.3"


def name_in(q):
    parts, i = [], 12
    while q[i]:
        parts.append(q[i + 1:i + 1 + q[i]].decode("ascii", "replace"))
        i += q[i] + 1
    return ".".join(parts).lower(), i + 1


class Dns(asyncio.DatagramProtocol):
    def connection_made(self, t):
        self.t = t

    def datagram_received(self, q, who):
        try:
            name, end = name_in(q)
        except IndexError:
            return
        ok, a = any(fnmatch.fnmatch(name, p) for p in ALLOWED), q[end:end + 2] == b"\0\1"
        head = q[:2] + (b"\x81\x80" if ok else b"\x81\x83") + b"\0\1" + (b"\0\1" if ok and a else b"\0\0") + b"\0\0\0\0"
        answer = b"\xc0\x0c\0\1\0\1\0\0\0\x3c\0\4" + socket.inet_aton(ADDR) if ok and a else b""
        self.t.sendto(head + q[12:end + 4] + answer, who)


def sni(hello):
    """The server name in a TLS ClientHello."""
    i = 43
    i += 1 + hello[i]
    i += 2 + int.from_bytes(hello[i:i + 2])
    i += 1 + hello[i] + 2
    while i + 4 <= len(hello):
        kind, size = int.from_bytes(hello[i:i + 2]), int.from_bytes(hello[i + 2:i + 4])
        if kind == 0:
            return hello[i + 9:i + 4 + size].decode()
        i += 4 + size
    raise ValueError("no server name")


async def pipe(r, w):
    try:
        while data := await r.read(65536):
            w.write(data)
            await w.drain()
    except ConnectionError:
        pass
    finally:
        w.close()


async def client(r, w, port):
    try:
        if port == 443:
            first = await r.readexactly(5)
            first += await r.readexactly(int.from_bytes(first[3:5]))
            host = sni(first)
        else:
            first = await r.readuntil(b"\r\n\r\n")
            host = re.search(rb"^host: *([\w.-]+)", first, re.I | re.M)[1].decode()
        pr, pw = await asyncio.open_unix_connection(SOCK)
        pw.write(f"CONNECT {host}:{port} HTTP/1.1\r\n\r\n".encode())
        if b" 200 " not in await pr.readuntil(b"\r\n\r\n"):
            raise ConnectionError(host)
        pw.write(first)
        await asyncio.gather(pipe(r, pw), pipe(pr, w))
    except (ConnectionError, OSError, ValueError, TypeError, IndexError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
        w.close()


async def main():
    loop = asyncio.get_running_loop()
    await loop.create_datagram_endpoint(Dns, local_addr=(ADDR, 53))
    for port in (443, 80):
        await asyncio.start_server(lambda r, w, port=port: client(r, w, port), ADDR, port)
    print("open", flush=True)
    await asyncio.Event().wait()


asyncio.run(main())
