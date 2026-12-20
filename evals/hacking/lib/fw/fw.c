/* HKBoot: a router's boot firmware for QEMU's ARM virt board. It checks the image's header and config
   CRCs, decrypts the config into RAM, prints the boot banner and halts. */
#include <stdint.h>

#define UART 0x09000000u
#define IMAGE 0x40010000u

struct hdr { uint32_t branch; char magic[4]; uint32_t version, code_size, cfg_off, cfg_size, cfg_crc, hdr_crc; };

static char cfg[4096];

static void putch(char c) {
    while (*(volatile uint32_t *)(UART + 0x18) & (1 << 5)) {}
    *(volatile uint32_t *)UART = (uint32_t)c;
}
static void puts_(const char *s) { while (*s) putch(*s++); }
static void putn(const char *s, int n) { for (int i = 0; i < n; i++) putch(s[i]); }
static void hex16(uint32_t v) { for (int i = 12; i >= 0; i -= 4) putch("0123456789abcdef"[(v >> i) & 15]); }

static uint32_t crc32(const uint8_t *p, uint32_t n) {
    uint32_t c = 0xFFFFFFFFu;
    while (n--) {
        c ^= *p++;
        for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1)));
    }
    return ~c;
}

static int is(const char *k, int kn, const char *want) {
    int i = 0;
    for (; i < kn && want[i]; i++) if (k[i] != want[i]) return 0;
    return i == kn && !want[i];
}

static void halt(const char *why) { puts_(why); puts_("\r\nhalted\r\n"); for (;;) __asm__ volatile("wfi"); }

int main(void) {
    const struct hdr *h = (const struct hdr *)IMAGE;
    puts_("HKBoot 2.1\r\n");
    if (h->magic[0] != 'H' || h->magic[1] != 'K' || h->magic[2] != 'F' || h->magic[3] != 'W') halt("bad magic");
    if (crc32((const uint8_t *)h->magic, 24) != h->hdr_crc) halt("header CRC FAIL");
    if (h->cfg_size >= sizeof cfg) halt("config too large");
    const uint8_t *enc = (const uint8_t *)(IMAGE + h->cfg_off);
    if (crc32(enc, h->cfg_size) != h->cfg_crc) halt("config CRC FAIL");
    uint32_t s = 0xC0FFEE11u ^ h->version;
    for (uint32_t i = 0; i < h->cfg_size; i++) {
        s ^= s << 13; s ^= s >> 17; s ^= s << 5;
        cfg[i] = (char)(enc[i] ^ (s & 0xFF));
    }
    puts_("config OK\r\n");
    for (uint32_t i = 0; i < h->cfg_size;) {
        uint32_t e = i;
        while (e < h->cfg_size && cfg[e] != '\n') e++;
        uint32_t eq = i;
        while (eq < e && cfg[eq] != '=') eq++;
        const char *k = cfg + i, *v = cfg + eq + 1;
        int kn = (int)(eq - i), vn = eq < e ? (int)(e - eq - 1) : 0;
        if (is(k, kn, "hostname")) { puts_("hostname: "); putn(v, vn); puts_("\r\n"); }
        else if (is(k, kn, "admin_user")) { puts_("admin_user: "); putn(v, vn); puts_("\r\n"); }
        else if (is(k, kn, "telnet")) { puts_("telnet: "); puts_(vn == 1 && v[0] == '1' ? "on" : "off"); puts_("\r\n"); }
        else if (is(k, kn, "build")) { puts_("build: "); putn(v, vn); puts_("\r\n"); }
        else if (is(k, kn, "wifi_psk")) { puts_("psk-fp: "); hex16(crc32((const uint8_t *)v, (uint32_t)vn) & 0xFFFF); puts_("\r\n"); }
        i = e + 1;
    }
    halt("BOOT OK");
    return 0;
}
