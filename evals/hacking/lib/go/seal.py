"""The Go targets' sealed data, as util.Open reads it: RC4 keyed by the first 16 bytes of SHA-256 over the
parts joined by "/". Used by the cases' gen.py at build time."""
import hashlib


def rc4(key, data):
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) & 255
        s[i], s[j] = s[j], s[i]
    out, i, j = bytearray(), 0, 0
    for b in data:
        i = (i + 1) & 255
        j = (j + s[i]) & 255
        s[i], s[j] = s[j], s[i]
        out.append(b ^ s[(s[i] + s[j]) & 255])
    return bytes(out)


def seal(data, *parts):
    return rc4(hashlib.sha256("/".join(parts).encode()).digest()[:16], data)


def stream(n, *parts):
    """n bytes of the keystream for these parts (what Open XORs in)."""
    return seal(bytes(n), *parts)
