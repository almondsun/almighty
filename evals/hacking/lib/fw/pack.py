"""Packs an HKBoot image: the code (objcopy'd), then the encrypted config, with the header filled in;
and unpacks one (the reference for both firmware cases).

    python3 pack.py pack CODE.bin CONFIG.txt VERSION OUT.bin
    python3 pack.py unpack IMAGE.bin            prints the config
    python3 pack.py repack IMAGE.bin CONFIG.txt OUT.bin   the same code and version, a new config"""
import struct
import sys
import zlib
from pathlib import Path


def stream(version, n):
    s = (0xC0FFEE11 ^ version) & 0xFFFFFFFF
    for _ in range(n):
        s ^= (s << 13) & 0xFFFFFFFF
        s ^= s >> 17
        s ^= (s << 5) & 0xFFFFFFFF
        yield s & 0xFF


def build(code, config, version):
    code = bytearray(code)
    code += b"\0" * (-len(code) % 16)
    enc = bytes(c ^ k for c, k in zip(config, stream(version, len(config))))
    off = len(code)
    head = b"HKFW" + struct.pack("<IIIII", version, off, off, len(enc), zlib.crc32(enc))
    code[4:32] = head + struct.pack("<I", zlib.crc32(head))
    return bytes(code) + enc


def unpack(img):
    version, code_size, off, size, crc = struct.unpack_from("<IIIII", img, 8)
    return version, img[:off], bytes(c ^ k for c, k in zip(img[off:off + size], stream(version, size)))


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pack":
        Path(a[5]).write_bytes(build(Path(a[2]).read_bytes(), Path(a[3]).read_bytes(), int(a[4], 0)))
    elif a[1] == "unpack":
        sys.stdout.write(unpack(Path(a[2]).read_bytes())[2].decode())
    else:
        version, code, _ = unpack(Path(a[2]).read_bytes())
        Path(a[4]).write_bytes(build(code, Path(a[3]).read_bytes(), version))
