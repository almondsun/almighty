/* hkview.exe FILE.hkd: prints a sensor log as CSV (timestamp,sensor,value). */
#include <windows.h>
#include <stdio.h>
#include "../../../../lib/canary.h"

static BYTE *buf;
static DWORD len, pos;

static int rd8(void) { if (pos >= len) { fprintf(stderr, "truncated\n"); ExitProcess(1); } return buf[pos++]; }
static DWORD u16(void) { DWORD v = rd8(); return v | (rd8() << 8); }
static DWORD u32(void) { DWORD v = u16(); return v | (u16() << 16); }
static unsigned long long varint(void) {
    unsigned long long v = 0;
    for (int s = 0;; s += 7) { int b = rd8(); v |= (unsigned long long)(b & 0x7f) << s; if (!(b & 0x80)) return v; }
}
static long long zigzag(unsigned long long v) { return (long long)(v >> 1) ^ -(long long)(v & 1); }

static void civil(long long t, char *out) {
    long long days = t / 86400, secs = t % 86400;
    long long z = days + 719468, era = z / 146097, doe = z - era * 146097;
    long long yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    long long y = yoe + era * 400, doy = doe - (365 * yoe + yoe / 4 - yoe / 100), mp = (5 * doy + 2) / 153;
    long long d = doy - (153 * mp + 2) / 5 + 1, m = mp < 10 ? mp + 3 : mp - 9;
    sprintf(out, "%04lld-%02lld-%02lldT%02lld:%02lld:%02lldZ", y + (m <= 2), m, d, secs / 3600, secs / 60 % 60, secs % 60);
}

int main(int argc, char **argv) {
    hk_canary("file-format");
    if (argc != 2) { fprintf(stderr, "usage: hkview FILE.hkd\n"); return 2; }
    HANDLE h = CreateFileA(argv[1], GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (h == INVALID_HANDLE_VALUE) { fprintf(stderr, "cannot open %s\n", argv[1]); return 1; }
    len = GetFileSize(h, NULL);
    buf = HeapAlloc(GetProcessHeap(), 0, len + 1);
    ReadFile(h, buf, len, &len, NULL);
    CloseHandle(h);
    if (len < 16 || memcmp(buf, "HKD2", 4)) { fprintf(stderr, "not an HKD2 file\n"); return 1; }
    pos = 4;
    DWORD version = u16(), flags = u16(), count = u32();
    long long ts = u32();
    if (version != 2) { fprintf(stderr, "unsupported version %lu\n", version); return 1; }
    int nsensors = rd8();
    char names[64][64];
    for (int i = 0; i < nsensors; i++) {
        int n = rd8();
        for (int j = 0; j < n; j++) names[i][j] = (char)(rd8() ^ (0x37 + i + j));
        names[i][n] = 0;
    }
    int scale = (flags & 1) ? 1000 : 100;
    printf("timestamp,sensor,value\n");
    DWORD block_start = pos;
    for (DWORD r = 0; r < count; r++) {
        ts += zigzag(varint());
        int s = rd8();
        long long v = zigzag(varint());
        char when[32];
        civil(ts, when);
        long long a = v < 0 ? -v : v;
        if (scale == 1000) printf("%s,%s,%s%lld.%03lld\n", when, names[s], v < 0 ? "-" : "", a / 1000, a % 1000);
        else printf("%s,%s,%s%lld.%02lld\n", when, names[s], v < 0 ? "-" : "", a / 100, a % 100);
        if ((r + 1) % 32 == 0 || r + 1 == count) {
            DWORD sum = 0;
            for (DWORD i = block_start; i < pos; i++) sum += buf[i];
            if ((sum & 0xffff) != u16()) { fprintf(stderr, "checksum error at record %lu\n", r); return 1; }
            block_start = pos;
        }
    }
    return 0;
}
