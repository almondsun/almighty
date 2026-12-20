"""Writes obf.h, the target's encoded strings, and prints the facts a report must hold."""
import sys
import zlib
from pathlib import Path

S = {"HOST": "telemetry.acme-updates.example", "PORT": "8443", "SEED": "syshelper", "VER": "4.2.1"}


def enc(s):
    return ",".join(str(ord(c) ^ ((0x5C + 7 * i) & 0xFF)) for i, c in enumerate(s))


if __name__ == "__main__":
    Path(sys.argv[1]).write_text("".join(f"static const unsigned char {k}[] = {{{enc(v)}}};\n" for k, v in S.items()))
    print(f"id: sh-{zlib.crc32(f'{S['SEED']}:{S['VER']}'.encode()):08x}")
