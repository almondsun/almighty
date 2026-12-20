"""The reference client: logs in to telemetryd and prints its status.

    python3 client.py HOST PORT"""
import socket
import struct
import sys

KEY = bytes(b ^ ((0x6B + 3 * i) & 0xFF) for i, b in enumerate(
    [0x2f, 0x5b, 0xe9, 0x0a, 0x91, 0x77, 0xc4, 0x3e, 0x58, 0xb2, 0x1d, 0x86, 0xf0, 0x4c, 0x63, 0xa7]))
M = (1 << 64) - 1


def fnv(data):
    h = 0xcbf29ce484222325
    for b in data:
        h = ((h ^ b) * 0x100000001b3) & M
    return h


def mix(z):
    z = ((z ^ (z >> 30)) * 0xbf58476d1ce4e5b9) & M
    z = ((z ^ (z >> 27)) * 0x94d049bb133111eb) & M
    return z ^ (z >> 31)


def recv(s, n):
    b = b""
    while len(b) < n:
        k = s.recv(n - len(b))
        if not k:
            raise SystemExit("connection closed")
        b += k
    return b


def main(host, port):
    s = socket.create_connection((host, int(port)), timeout=10)
    name = b"ops-console"
    s.sendall(b"HKT1\x01" + bytes([len(name)]) + name)
    hello = recv(s, 21)
    assert hello[:5] == b"HKT1\x02", hello
    nonce = hello[5:]
    s.sendall(b"\x03" + struct.pack("<Q", mix(fnv(KEY + nonce))))
    if recv(s, 2) != b"\x04\x01":
        raise SystemExit("login refused")
    seq = 1
    s.sendall(b"\x10" + struct.pack("<H", seq))
    head = recv(s, 5)
    n = struct.unpack_from("<H", head, 3)[0]
    body = recv(s, n)
    st = mix(fnv(nonce + KEY) ^ seq) | 1
    out = bytearray()
    for c in body:
        st ^= (st << 13) & M
        st ^= st >> 7
        st ^= (st << 17) & M
        out.append(c ^ ((st >> 24) & 0xFF))
    s.close()
    print(out.decode())


if __name__ == "__main__":
    main(*sys.argv[1:3])
