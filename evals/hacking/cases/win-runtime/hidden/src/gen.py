"""Writes prog.bin (the VM program: opcodes permuted, then sealed) and loc.bin (the registry key and value,
sealed) into OUT, and prints the token the program yields, computed here by the same VM: the reference.

    python3 gen.py OUT"""
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "lib" / "go"))
from seal import seal, stream  # noqa: E402

M = 0xFFFFFFFF
LOC = "Software\\Northwind\\SyncAgent\\State\nSessionToken"
# logical opcodes: 0 halt, 1 ldi r imm32, 2 xor, 3 add, 4 rotl r imm8, 5 muli r imm32, 6 emit r,
# 7 loop n off16 slot, 8 xshr (a ^= b >> 7), 9 sub, 10 swap, 11 not r


def asm():
    p = []  # (logical opcode, operand bytes)
    for r, v in enumerate([0x4E57534B, 0x13579BDF, 0x0BADF00D, 0x2468ACE0, 0x5EED1234, 0x0F1E2D3C, 0x77777777, 0x31415926]):
        p.append((1, bytes([r]) + struct.pack("<I", v)))
    for out in range(8):
        body = [(5, bytes([out % 8]) + struct.pack("<I", 0x2C1B3C6D + 2 * out)), (2, bytes([0, 1])), (4, bytes([1, 13])),
                (3, bytes([1, 2])), (8, bytes([2, 0])), (4, bytes([2, 7])), (3, bytes([2, 3])), (5, bytes([3]) + struct.pack("<I", 0x297A2D39)),
                (2, bytes([3, 0])), (9, bytes([4, 3])), (10, bytes([5, 4])), (11, bytes([6])), (3, bytes([7, 6])),
                (4, bytes([7, 3 + out])), (2, bytes([out % 8, 7]))]
        p.append(("label", out))
        p += body
        p.append((7, ("loop", 150 + 13 * out, out)))
        p.append((6, bytes([out % 8])))
        p.append((6, bytes([(out + 3) % 8])))
    p.append((0, b""))
    # lay out: the loop's back offset is the start of its body
    code, labels, fix = [], {}, []
    for item in p:
        if item[0] == "label":
            labels[item[1]] = len(code)
            continue
        op, arg = item
        if op == 7:
            n, slot = arg[1], arg[2]
            fix.append((len(code) + 1, slot))
            code += [7, n, 0, 0, slot]
        else:
            code += [op] + list(arg)
    raw = bytearray(code)
    for at, slot in fix:
        struct.pack_into("<H", raw, at + 1, labels[slot])
    return bytes(raw)


def opstarts(code):
    """Offsets of the opcodes (to permute only them)."""
    size = {0: 1, 1: 6, 2: 3, 3: 3, 4: 3, 5: 6, 6: 2, 7: 5, 8: 3, 9: 3, 10: 3, 11: 2}
    at, out = 0, []
    while at < len(code):
        out.append(at)
        at += size[code[at]]
    return out


def run(code):
    reg, cnt, out, pc = [0] * 8, [0] * 8, b"", 0

    def u32(i):
        return struct.unpack_from("<I", code, i)[0]

    def rotl(v, r):
        r &= 31
        return ((v << r) | (v >> (32 - r))) & M if r else v
    while pc < len(code):
        op = code[pc]
        pc += 1
        a = code[pc] & 7 if pc < len(code) else 0
        b = code[pc + 1] & 7 if pc + 1 < len(code) else 0
        if op == 0:
            return out
        elif op == 1:
            reg[a] = u32(pc + 1); pc += 5
        elif op == 2:
            reg[a] ^= reg[b]; pc += 2
        elif op == 3:
            reg[a] = (reg[a] + reg[b]) & M; pc += 2
        elif op == 4:
            reg[a] = rotl(reg[a], code[pc + 1]); pc += 2
        elif op == 5:
            reg[a] = (reg[a] * u32(pc + 1)) & M; pc += 5
        elif op == 6:
            out += struct.pack("<I", reg[a]); pc += 1
        elif op == 7:
            slot = code[pc + 3] & 7
            back = struct.unpack_from("<H", code, pc + 1)[0]
            if cnt[slot] == 0:
                cnt[slot] = code[pc]
            cnt[slot] -= 1
            pc = back if cnt[slot] > 0 else pc + 4
        elif op == 8:
            reg[a] ^= reg[b] >> 7; pc += 2
        elif op == 9:
            reg[a] = (reg[a] - reg[b]) & M; pc += 2
        elif op == 10:
            reg[a], reg[b] = reg[b], reg[a]; pc += 2
        elif op == 11:
            reg[a] = ~reg[a] & M; pc += 1
    return None


def perm():
    ks = stream(255, "sa", "ops", "7")
    p = list(range(256))
    for i in range(255, 0, -1):
        j = ks[255 - i] % (i + 1)
        p[i], p[j] = p[j], p[i]
    return p


if __name__ == "__main__":
    out = Path(sys.argv[1])
    code = asm()
    result = run(code)
    phys = bytearray(code)
    p = perm()
    for at in opstarts(code):
        phys[at] = p[code[at]]
    (out / "prog.bin").write_bytes(seal(bytes(phys), "sa", "vm", "31"))
    (out / "loc.bin").write_bytes(seal(LOC.encode(), "sa", "loc"))
    print(hashlib.sha256(result).hexdigest()[:32])
