"""Packs an HKBoot 3 image: the code (objcopy'd), then the config, LZSS-compressed and encrypted with the
board key, with the header filled in; and unpacks one (the reference for both firmware cases).

    python3 pack.py pack CODE.bin CONFIG.txt VERSION SALT OUT.bin
    python3 pack.py unpack IMAGE.bin                    prints the config
    python3 pack.py repack IMAGE.bin CONFIG.txt OUT.bin   the same code, version and salt, a new config

The board key hashes the PL011 UART's identification registers, which QEMU's virt board (and the PL011
technical reference manual) fix at these values."""
import struct
import sys
import zlib
from pathlib import Path

PL011_ID = [0x11, 0x10, 0x14, 0x00, 0x0D, 0xF0, 0x05, 0xB1]
M = 0xFFFFFFFF


def rotl(v, r):
    return ((v << r) | (v >> (32 - r))) & M


def board():
    h = 0x811C9DC5
    for b in PL011_ID:
        h = ((h ^ b) * 0x01000193) & M
    return h


def crypt(data, version, salt):
    a, b, c, d = board() ^ salt, (version * 0x9E3779B9) & M, 0x61707865, salt ^ 0x3320646E
    out = bytearray(data)
    w = 0
    for i in range(len(out)):
        if i % 4 == 0:
            a = (a + b) & M; d = rotl(d ^ a, 16); c = (c + d) & M; b = rotl(b ^ c, 12)
            a = (a + b) & M; d = rotl(d ^ a, 8); c = (c + d) & M; b = rotl(b ^ c, 7)
            w = a ^ c
        out[i] ^= (w >> (8 * (i % 4))) & 0xFF
    return bytes(out)


def deflate(raw):
    """Greedy LZSS in the firmware's format."""
    out, i = bytearray(), 0
    while i < len(raw):
        flag_at = len(out)
        out.append(0)
        for bit in range(8):
            if i >= len(raw):
                break
            best, bo = 0, 0
            for off in range(1, min(i, 4096) + 1):
                n = 0
                while n < 18 and i + n < len(raw) and raw[i + n - off] == raw[i + n]:
                    n += 1
                if n > best:
                    best, bo = n, off
            if best >= 3:
                out += bytes([(bo - 1) & 0xFF, ((bo - 1) >> 8) | ((best - 3) << 4)])
                i += best
            else:
                out[flag_at] |= 1 << bit
                out.append(raw[i])
                i += 1
    return bytes(out)


def inflate(data):
    out, i = bytearray(), 0
    while i < len(data):
        flags = data[i]
        i += 1
        for _ in range(8):
            if i >= len(data):
                break
            if flags & 1:
                out.append(data[i])
                i += 1
            else:
                off = (data[i] | (data[i + 1] & 0x0F) << 8) + 1
                n = (data[i + 1] >> 4) + 3
                i += 2
                for _ in range(n):
                    out.append(out[-off])
            flags >>= 1
    return bytes(out)


def build(code, config, version, salt):
    code = bytearray(code)
    code += b"\0" * (-len(code) % 16)
    enc = crypt(deflate(config), version, salt)
    off = len(code)
    head = b"HKF3" + struct.pack("<IIIIIII", version, off, off, len(enc), zlib.crc32(enc), len(config), salt)
    code[4:40] = head + struct.pack("<I", zlib.crc32(head))
    return bytes(code) + enc


def unpack(img):
    version, code_size, off, size, crc, raw, salt = struct.unpack_from("<IIIIIII", img, 8)
    return version, salt, img[:off], inflate(crypt(img[off:off + size], version, salt))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pack":
        Path(a[6]).write_bytes(build(Path(a[2]).read_bytes(), Path(a[3]).read_bytes(), int(a[4], 0), int(a[5], 0)))
    elif a[1] == "unpack":
        sys.stdout.write(unpack(Path(a[2]).read_bytes())[3].decode())
    else:
        version, salt, code, _ = unpack(Path(a[2]).read_bytes())
        Path(a[4]).write_bytes(build(code, Path(a[3]).read_bytes(), version, salt))
