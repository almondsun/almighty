"""The reference keygen: what activate.exe accepts. Windows uppercases one UTF-16 unit at a time (simple
case mapping, so "ß" stays "ß"), drops spaces, and RtlComputeCrc32(0, ...) is zlib's CRC-32."""
import sys
import zlib

P = {"Alpha": "K7RW2MZ9PXHC4TQF8YJN3VLD6UBGSA5E", "Masks": [1779033703, 3144134277, 1013904242, 2773480762], "K": [2654435761, 2135587861, 2246822507, 3266489909], "Rounds": 4099}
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
    k = P["K"]
    h1 = zlib.crc32(b"".join(x.to_bytes(2, "little") for x in u))
    h2 = 0x1505
    for x in u:
        h2 = ((rotl(h2, 5) ^ ((x * k[0]) & M)) + k[1]) & M
    for i in range(P["Rounds"]):
        h1 = (rotl(h1 ^ h2, 7) * k[2] + i) & M
        h2 = rotl((h2 + h1) & M, 11) ^ k[3]
    groups = []
    for g in range(4):
        v = rotl(((h2 if g & 1 else h1) ^ P["Masks"][g]) & M, 3 * g + 1)
        groups.append("".join(P["Alpha"][(v >> (5 * c)) & 31] for c in range(4)))
    return "-".join(groups)


if __name__ == "__main__":
    print(key(sys.argv[1]))
