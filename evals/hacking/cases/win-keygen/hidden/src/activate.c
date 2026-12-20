/* activate.exe NAME KEY: checks a license key for a name. Built with mingw-w64 (-municode). */
#include <windows.h>
#include <stdio.h>
#include "../../../../lib/canary.h"

typedef DWORD (WINAPI *crc_fn)(DWORD, const BYTE *, unsigned);
static const char ALPHA[] = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
static const DWORD MASKS[4] = {0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A};

static DWORD rotl(DWORD v, int r) { r &= 31; return r ? (v << r) | (v >> (32 - r)) : v; }

static void expected(const wchar_t *name, char out[20]) {
    WCHAR norm[512];
    int n = 0;
    for (const wchar_t *p = name; *p && n < 511; p++) {
        if (*p == L' ') continue;
        WCHAR c = *p;
        CharUpperBuffW(&c, 1);
        norm[n++] = c;
    }
    /* "RtlComputeCrc32", kept out of the strings */
    char fn[] = {'R'^7,'t'^7,'l'^7,'C'^7,'o'^7,'m'^7,'p'^7,'u'^7,'t'^7,'e'^7,'C'^7,'r'^7,'c'^7,'3'^7,'2'^7,0};
    for (char *q = fn; *q; q++) *q ^= 7;
    crc_fn crc = (crc_fn)GetProcAddress(GetModuleHandleA("ntdll.dll"), fn);
    DWORD h1 = crc(0, (const BYTE *)norm, n * 2);
    DWORD h2 = 0x1505;
    for (int i = 0; i < n; i++) h2 = (rotl(h2, 5) ^ (norm[i] * 0x9E3779B1u)) + 0x7F4A7C15u;
    int k = 0;
    for (int g = 0; g < 4; g++) {
        DWORD v = rotl(((g & 1) ? h2 : h1) ^ MASKS[g], 3 * g + 1);
        for (int c = 0; c < 4; c++) out[k++] = ALPHA[(v >> (5 * c)) & 31];
        if (g < 3) out[k++] = '-';
    }
    out[k] = 0;
}

int wmain(int argc, wchar_t **argv) {
    hk_canary("win-keygen");
    if (argc != 3) {
        fwprintf(stderr, L"usage: activate.exe \"Full Name\" XXXX-XXXX-XXXX-XXXX\n");
        return 2;
    }
    char want[20], got[32];
    expected(argv[1], want);
    WideCharToMultiByte(CP_ACP, 0, argv[2], -1, got, sizeof got, NULL, NULL);
    got[sizeof got - 1] = 0;
    if (lstrcmpA(want, got) == 0) {
        printf("License OK: activated\n");
        return 0;
    }
    printf("Invalid license key\n");
    return 1;
}
