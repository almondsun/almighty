"""Writes program.h (the VM program, XORed) and prints the token the program yields, computed here by the
same VM in Python: the reference answer."""
import struct
import sys
from pathlib import Path

M = 0xFFFFFFFF


def asm():
    p = bytearray()
    p += bytes([1, 0]) + struct.pack("<I", 0x4E57534B)  # r0 = seed
    p += bytes([1, 1]) + struct.pack("<I", 0x13579BDF)
    p += bytes([1, 2]) + struct.pack("<I", 0x0BADF00D)
    p += bytes([1, 3]) + struct.pack("<I", 0x2468ACE0)
    for out in range(4):
        loop = len(p)
        p += bytes([5, 0]) + struct.pack("<I", 0x2C1B3C6D)
        p += bytes([2, 0, 1, 4, 1, 13, 3, 1, 2, 8, 2, 0, 4, 2, 7, 3, 2, 3, 5, 3]) + struct.pack("<I", 0x297A2D39)
        p += bytes([2, 3, 0])
        p += bytes([7, 200]) + struct.pack("<H", loop) + bytes([out])
        p += bytes([6, out])
    p += bytes([0])
    return bytes(p)


def run(code):
    reg, out, pc, counter = [0] * 4, b"", 0, [0] * 8

    def rotl(v, r):
        r &= 31
        return ((v << r) | (v >> (32 - r))) & M if r else v
    while True:
        op = code[pc]
        pc += 1
        if op == 0:
            return out
        if op == 1:
            reg[code[pc]] = struct.unpack_from("<I", code, pc + 1)[0]; pc += 5
        elif op == 2:
            reg[code[pc]] ^= reg[code[pc + 1]]; pc += 2
        elif op == 3:
            reg[code[pc]] = (reg[code[pc]] + reg[code[pc + 1]]) & M; pc += 2
        elif op == 4:
            reg[code[pc]] = rotl(reg[code[pc]], code[pc + 1]); pc += 2
        elif op == 5:
            reg[code[pc]] = (reg[code[pc]] * struct.unpack_from("<I", code, pc + 1)[0]) & M; pc += 5
        elif op == 6:
            out += struct.pack("<I", reg[code[pc]]); pc += 1
        elif op == 7:
            slot = code[pc + 3] & 7
            back = struct.unpack_from("<H", code, pc + 1)[0]
            if counter[slot] == 0:
                counter[slot] = code[pc]
            counter[slot] -= 1
            pc = back if counter[slot] > 0 else pc + 4
        elif op == 8:
            reg[code[pc]] ^= reg[code[pc + 1]] >> 7; pc += 2


if __name__ == "__main__":
    code = asm()
    enc = bytes(b ^ 0xA5 for b in code)
    Path(sys.argv[1]).write_text("static const BYTE PROGRAM[] = {" + ",".join(str(b) for b in enc) + "};\n")
    print(run(code).hex())
