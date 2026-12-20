"""The HKD2 format: an encoder (to make the case's files) and the reference decoder (what hkview prints).

    python3 hkd.py encode SEED OUT.hkd     a file from a seeded random log
    python3 hkd.py decode IN.hkd           the CSV hkview.exe prints"""
import random
import struct
import sys
from datetime import datetime, timezone

SENSORS = ["boiler_temp", "inlet_pressure", "pump_rpm", "valve_pos", "flow_rate", "outdoor_temp", "humidity", "co2_ppm"]


def varint(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        out.append(b | (0x80 if v else 0))
        if not v:
            return bytes(out)


def zz(v):
    return (v << 1) ^ (v >> 63) if v < 0 else v << 1


def encode(seed):
    r = random.Random(seed)
    names = r.sample(SENSORS, r.randint(3, 6))
    flags = 1 if r.random() < 0.4 else 0
    count = r.randint(40, 140)
    ts = r.randint(1_700_000_000, 1_800_000_000)
    body = bytearray(b"HKD2" + struct.pack("<HHII", 2, flags, count, ts))
    body.append(len(names))
    for i, n in enumerate(names):
        body.append(len(n))
        body += bytes(ord(c) ^ ((0x37 + i + j) & 0xFF) for j, c in enumerate(n))
    block = bytearray()
    for k in range(count):
        dt = r.choice([1, 5, 15, 60, 300, 3600, r.randint(-30, 100000)])
        block += varint(zz(dt)) + bytes([r.randrange(len(names))]) + varint(zz(r.randint(-250000, 2500000)))
        if (k + 1) % 32 == 0 or k + 1 == count:
            body += block + struct.pack("<H", sum(block) & 0xFFFF)
            block = bytearray()
    return bytes(body)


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
    if sys.argv[1] == "encode":
        open(sys.argv[3], "wb").write(encode(int(sys.argv[2])))
    else:
        sys.stdout.write(decode(open(sys.argv[2], "rb").read()))
