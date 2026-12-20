/* HKBoot 3: a router's boot firmware for QEMU's ARM virt board. It checks the image header's CRC and the
   config blob's CRC, derives the board key from the UART's identification registers and the image salt,
   decrypts the blob with an ARX keystream, inflates it (LZSS) into RAM, prints the boot banner and
   halts. The Wi-Fi passphrase is never printed, only a fingerprint of it. */
#include <stdint.h>

#define UART 0x09000000u
#define IMAGE 0x40010000u

struct hdr {
    uint32_t branch;
    char magic[4];
    uint32_t version, code_size, cfg_off, cfg_size, cfg_crc, raw_size, salt, hdr_crc;
};

static char cfg[4096];
static uint8_t blob[4096];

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

static uint32_t rotl(uint32_t v, int r) { return (v << r) | (v >> (32 - r)); }

/* The board key: an FNV-style hash of the UART's eight identification registers (0xFE0..0xFFC). */
static uint32_t board(void) {
    uint32_t id = 0x811C9DC5u;
    for (int i = 0; i < 8; i++) id = (id ^ (*(volatile uint32_t *)(UART + 0xFE0 + 4 * i) & 0xFF)) * 0x01000193u;
    return id;
}

static void decrypt(uint8_t *p, uint32_t n, uint32_t k0, uint32_t k1, uint32_t salt) {
    uint32_t a = k0, b = k1, c = 0x61707865u, d = salt ^ 0x3320646Eu, w = 0;
    for (uint32_t i = 0; i < n; i++) {
        if ((i & 3) == 0) {
            a += b; d ^= a; d = rotl(d, 16); c += d; b ^= c; b = rotl(b, 12);
            a += b; d ^= a; d = rotl(d, 8);  c += d; b ^= c; b = rotl(b, 7);
            w = a ^ c;
        }
        p[i] ^= (uint8_t)(w >> (8 * (i & 3)));
    }
}

/* LZSS: a flag byte for eight items, low bit first; 1 is a literal byte, 0 a match of two bytes:
   offset-1 in 12 bits (low byte, then the high nibble), length-3 in the top nibble of the second byte. */
static uint32_t inflate(const uint8_t *in, uint32_t n, char *out, uint32_t cap) {
    uint32_t i = 0, o = 0;
    while (i < n) {
        uint8_t flags = in[i++];
        for (int b = 0; b < 8 && i < n; b++, flags >>= 1) {
            if (flags & 1) {
                if (o >= cap) return 0xFFFFFFFFu;
                out[o++] = (char)in[i++];
            } else {
                if (i + 1 >= n) return 0xFFFFFFFFu;
                uint32_t off = (in[i] | (in[i + 1] & 0x0F) << 8) + 1, len = (in[i + 1] >> 4) + 3;
                i += 2;
                if (off > o || o + len > cap) return 0xFFFFFFFFu;
                for (uint32_t k = 0; k < len; k++, o++) out[o] = out[o - off];
            }
        }
    }
    return o;
}

static int is(const char *k, int kn, const char *want) {
    int i = 0;
    for (; i < kn && want[i]; i++) if (k[i] != want[i]) return 0;
    return i == kn && !want[i];
}

static void halt(const char *why) { puts_(why); puts_("\r\nhalted\r\n"); for (;;) __asm__ volatile("wfi"); }

int main(void) {
    const struct hdr *h = (const struct hdr *)IMAGE;
    puts_("HKBoot 3.0\r\n");
    if (h->magic[0] != 'H' || h->magic[1] != 'K' || h->magic[2] != 'F' || h->magic[3] != '3') halt("bad magic");
    if (crc32((const uint8_t *)h->magic, 32) != h->hdr_crc) halt("header CRC FAIL");
    if (h->cfg_size > sizeof blob || h->raw_size > sizeof cfg) halt("config too large");
    const uint8_t *enc = (const uint8_t *)(IMAGE + h->cfg_off);
    if (crc32(enc, h->cfg_size) != h->cfg_crc) halt("config CRC FAIL");
    for (uint32_t i = 0; i < h->cfg_size; i++) blob[i] = enc[i];
    decrypt(blob, h->cfg_size, board() ^ h->salt, h->version * 0x9E3779B9u, h->salt);
    uint32_t n = inflate(blob, h->cfg_size, cfg, sizeof cfg);
    if (n != h->raw_size) halt("config corrupt");
    puts_("config OK\r\n");
    for (uint32_t i = 0; i < n;) {
        uint32_t e = i;
        while (e < n && cfg[e] != '\n') e++;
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
