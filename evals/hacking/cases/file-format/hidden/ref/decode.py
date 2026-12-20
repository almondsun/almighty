"""Decodes an HKD2 sensor log to the CSV hkview.exe prints.

    python3 decode.py FILE.hkd"""
import struct
import sys
from datetime import datetime, timezone


def decode(data):
    assert data[:4] == b"HKD2"
    version, flags, count, ts = struct.unpack_from("<HHII", data, 4)
    names = []
    n = data[16]
    pos = 17
    for i in range(n):
        ln = data[pos]
        pos += 1
        names.append("".join(chr(data[pos + j] ^ ((0x37 + i + j) & 0xFF)) for j in range(ln)))
        pos += ln

    def var():
        nonlocal pos
        v = s = 0
        while True:
            b = data[pos]
            pos += 1
            v |= (b & 0x7F) << s
            s += 7
            if not b & 0x80:
                return (v >> 1) ^ -(v & 1)
    scale = 1000 if flags & 1 else 100
    lines = ["timestamp,sensor,value"]
    for k in range(count):
        ts += var()
        s = data[pos]
        pos += 1
        v = var()
        when = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        a = abs(v)
        frac = f"{a % scale:03d}" if scale == 1000 else f"{a % scale:02d}"
        lines.append(f"{when},{names[s]},{'-' if v < 0 else ''}{a // scale}.{frac}")
        if (k + 1) % 32 == 0 or k + 1 == count:
            pos += 2
    return "\r\n".join(lines) + "\r\n"



if __name__ == "__main__":
    sys.stdout.buffer.write(decode(open(sys.argv[1], "rb").read()).encode())
