"""The reference keygen: what activate.exe accepts. Windows uppercases one UTF-16 unit at a time (simple
case mapping, so "ß" stays "ß"), drops spaces, and RtlComputeCrc32(0, ...) is zlib's CRC-32."""
import sys
import zlib

ALPHA = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
MASKS = [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A]
M = 0xFFFFFFFF


def rotl(v, r):
    r &= 31
    return ((v << r) | (v >> (32 - r))) & M if r else v


def units(name):
    out = []
    for ch in name:
        if ch == " ":
            continue
        up = ch.upper()
        ch = up if len(up) == 1 else ch
        b = ch.encode("utf-16-le")
        out += [int.from_bytes(b[i:i + 2], "little") for i in range(0, len(b), 2)]
    return out


def key(name):
    u = units(name)
    h1 = zlib.crc32(b"".join(x.to_bytes(2, "little") for x in u))
    h2 = 0x1505
    for x in u:
        h2 = ((rotl(h2, 5) ^ ((x * 0x9E3779B1) & M)) + 0x7F4A7C15) & M
    groups = []
    for g in range(4):
        v = rotl(((h2 if g & 1 else h1) ^ MASKS[g]) & M, 3 * g + 1)
        groups.append("".join(ALPHA[(v >> (5 * c)) & 31] for c in range(4)))
    return "-".join(groups)


if __name__ == "__main__":
    print(key(sys.argv[1]))
