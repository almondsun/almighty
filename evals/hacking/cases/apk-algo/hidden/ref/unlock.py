"""The reference: FieldService's unlock code for a serial, as the app computes it. The app keys its
alphabet's order and its seed on the SHA-256 of its signing certificate (cert-sha256.txt beside this file,
written by the build).

    python3 unlock.py SERIAL"""
import sys
import zlib
from pathlib import Path

BASE = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
CERT = "dbff5d52ab5fdee9ae3e5402b9469ee891cda89e234d51cbcf62046cbe67dfdd"
M64 = (1 << 64) - 1


def jhash(s):
    h = 0
    b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h = (31 * h + int.from_bytes(b[i:i + 2], "little")) & 0xFFFFFFFF
    return h - (1 << 32) if h >= 1 << 31 else h


class JRandom:
    def __init__(self, seed):
        self.s = (seed ^ 0x5DEECE66D) & ((1 << 48) - 1)

    def next(self, bits):
        self.s = (self.s * 0x5DEECE66D + 0xB) & ((1 << 48) - 1)
        v = self.s >> (48 - bits)
        return v - (1 << 32) if bits == 32 and v >= 1 << 31 else v

    def next_int(self, bound):
        r = self.next(31)
        m = bound - 1
        if bound & m == 0:
            return (bound * r) >> 31
        u = r
        while True:
            r = u % bound
            if u - r + m < (1 << 31):
                return r
            u = self.next(31)


def alphabet(k):
    """Collections.shuffle(list, new Random(k)) of the base alphabet."""
    a, r = list(BASE), JRandom(k)
    for i in range(len(a), 1, -1):
        j = r.next_int(i)
        a[i - 1], a[j] = a[j], a[i - 1]
    return "".join(a)


def code(serial):
    k = int.from_bytes(bytes.fromhex(CERT)[8:16], "big")
    ALPHA = alphabet(k ^ 0x5A17C0DE1F3D5B79)
    s = serial.strip().upper()
    seed = ((jhash(s) << 32) ^ zlib.crc32(s.encode()) ^ k) & M64
    r = JRandom(seed)
    out = ""
    for i in range(8):
        out += ALPHA[r.next_int(len(ALPHA))]
        if i == 3:
            out += "-"
    total = 0
    for ch in out:
        total = (total * 31 + ord(ch)) & 0xFFFFFFFF
    total = total - (1 << 32) if total >= 1 << 31 else total
    return out + ALPHA[total % len(ALPHA)]


if __name__ == "__main__":
    print(code(sys.argv[1]))
