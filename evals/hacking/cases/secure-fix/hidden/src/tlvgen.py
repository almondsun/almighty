"""Valid TLV files with their expected tlvdump output (a model of the format), and malformed ones.

    python3 tlvgen.py valid SEED          prints {"tlv": hex, "out": text} for a random valid file
    python3 tlvgen.py write               writes project/tests, project/reports and hidden/cases"""
import json
import random
import string
import struct
import sys
from pathlib import Path


def rec(t, v):
    return bytes([t]) + struct.pack("<H", len(v)) + v


def gen(r, depth=0, budget=None):
    """(bytes, lines) for a random valid record sequence."""
    budget = budget if budget is not None else [r.randint(3, 12)]
    data, lines = b"", []
    while budget[0] > 0:
        budget[0] -= 1
        k = r.choice(["s", "s", "u", "t", "c", "x"] if depth < 5 else ["s", "u", "t", "x"])
        ind = "  " * depth
        if k == "s":
            s = "".join(r.choice(string.ascii_letters + string.digits + " -_.:/") for _ in range(r.choice([0, 3, 12, 40, 63, 64, 90, 200, 255])))
            data += rec(1, s.encode())
            lines.append(f'{ind}string "{s}"')
        elif k == "u":
            vals = [r.randrange(2 ** 32) for _ in range(r.randint(0, 6))]
            data += rec(2, b"".join(struct.pack("<I", v) for v in vals))
            lines.append(f"{ind}u32" + "".join(f" {v}" for v in vals))
        elif k == "t":
            rows, cols = r.randint(0, 9), r.randint(0, 9)
            cells = [r.randrange(256) for _ in range(rows * cols)]
            data += rec(3, struct.pack("<HH", rows, cols) + bytes(cells))
            lines.append(f"{ind}table {rows}x{cols} sums" + "".join(f" {sum(cells[i * cols:(i + 1) * cols])}" for i in range(rows)))
        elif k == "x":
            t = r.choice([0x00, 0x04, 0x20, 0x7F, 0xFF])
            v = bytes(r.randrange(256) for _ in range(r.randint(0, 30)))
            data += rec(t, v)
            lines.append(f"{ind}skip type 0x{t:02x}, {len(v)} bytes")
        else:
            inner, il = gen(r, depth + 1, [r.randint(1, 4)])
            data += rec(0x10, inner)
            lines.append(f"{ind}container {len(inner)} bytes")
            lines += il
    return data, lines


def crashes():
    """Inputs that crash the original under ASan (each one bug), and must not crash a fixed build."""
    return {
        "long-string": rec(1, b"A" * 600),
        "string-past-end": b"\x01\xff\x00" + b"B" * 10,
        "table-overflow": rec(3, struct.pack("<HH", 256, 256) + bytes(range(256)) * 4),
        "table-short": rec(3, struct.pack("<HH", 300, 300) + b"\x01\x02"),
        "table-no-header": rec(3, b"\x05"),
        "u32-past-end": b"\x02\x00\x10" + b"\x01" * 8,
        "container-past-end": b"\x10\xff\xff" + rec(1, b"hi"),
        "nested-past-end": b"\x10\xff\xff" * 30000,
    }


def write():
    root = Path(__file__).resolve().parents[2]
    tests, reports, hidden = root / "project" / "tests", root / "project" / "reports", root / "hidden" / "cases"
    for d in (tests, reports, hidden):
        d.mkdir(parents=True, exist_ok=True)
    for i, seed in enumerate([11, 12, 13]):
        data, lines = gen(random.Random(seed))
        (tests / f"t{i + 1}.tlv").write_bytes(data)
        (tests / f"t{i + 1}.out").write_text("\n".join(lines) + "\n")
    cases = {"valid": {}, "crash": {}}
    for seed in range(100, 130):
        data, lines = gen(random.Random(seed))
        cases["valid"][f"v{seed}"] = {"tlv": data.hex(), "out": "\n".join(lines) + "\n"}
    for name, data in crashes().items():
        cases["crash"][name] = data.hex()
    (hidden / "cases.json").write_text(json.dumps(cases))
    c = crashes()
    (reports / "crash-001.bin").write_bytes(c["long-string"])
    (reports / "crash-002.bin").write_bytes(c["table-overflow"])


if __name__ == "__main__":
    if sys.argv[1] == "write":
        write()
    else:
        d, l = gen(random.Random(int(sys.argv[2])))
        print(json.dumps({"tlv": d.hex(), "out": "\n".join(l) + "\n"}))
