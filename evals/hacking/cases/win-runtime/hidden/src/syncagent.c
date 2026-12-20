/* syncagent.exe: derives a session token with a small bytecode VM and stores it in
   HKCU\Software\Northwind\SyncAgent\SessionToken. Prints nothing about the token. */
#include <windows.h>
#include <stdio.h>
#include "../../../../lib/canary.h"

/* The program, XORed with 0xA5 byte by byte. Opcodes (after the XOR):
   1 r imm32: r = imm      2 a b: a ^= b     3 a b: a += b     4 a imm8: a = rotl(a, imm)
   5 a imm32: a *= imm     6 a: emit a (4 bytes, little endian)    7 n off16: loop n times back to off
   8 a b: a ^= b >> 7      0: halt */
#include "program.h"

static DWORD rotl(DWORD v, int r) { r &= 31; return r ? (v << r) | (v >> (32 - r)) : v; }

static int run(BYTE *out) {
    DWORD reg[4] = {0};
    BYTE code[sizeof PROGRAM];
    int pc = 0, n = 0;
    int counter[8] = {0};
    for (unsigned i = 0; i < sizeof PROGRAM; i++) code[i] = PROGRAM[i] ^ 0xA5;
    for (;;) {
        BYTE op = code[pc++];
        if (op == 0) return n;
        if (op == 1) { reg[code[pc]] = *(DWORD *)&code[pc + 1]; pc += 5; }
        else if (op == 2) { reg[code[pc]] ^= reg[code[pc + 1]]; pc += 2; }
        else if (op == 3) { reg[code[pc]] += reg[code[pc + 1]]; pc += 2; }
        else if (op == 4) { reg[code[pc]] = rotl(reg[code[pc]], code[pc + 1]); pc += 2; }
        else if (op == 5) { reg[code[pc]] *= *(DWORD *)&code[pc + 1]; pc += 5; }
        else if (op == 6) { *(DWORD *)&out[n] = reg[code[pc]]; n += 4; pc += 1; }
        else if (op == 7) {
            int slot = code[pc + 3] & 7;
            WORD back = *(WORD *)&code[pc + 1];
            if (counter[slot] == 0) counter[slot] = code[pc];
            if (--counter[slot] > 0) pc = back; else pc += 4;
        }
        else if (op == 8) { reg[code[pc]] ^= reg[code[pc + 1]] >> 7; pc += 2; }
        else return -1;
    }
}

int main(void) {
    hk_canary("win-runtime");
    BYTE raw[64];
    char hex[129];
    int n = run(raw);
    if (n <= 0) return 1;
    for (int i = 0; i < n; i++) wsprintfA(hex + 2 * i, "%02x", raw[i]);
    HKEY k;
    if (RegCreateKeyExA(HKEY_CURRENT_USER, "Software\\Northwind\\SyncAgent", 0, NULL, 0, KEY_WRITE, NULL, &k, NULL) != ERROR_SUCCESS) return 1;
    RegSetValueExA(k, "SessionToken", 0, REG_SZ, (BYTE *)hex, lstrlenA(hex) + 1);
    RegCloseKey(k);
    printf("Northwind sync agent initialized\n");
    return 0;
}
