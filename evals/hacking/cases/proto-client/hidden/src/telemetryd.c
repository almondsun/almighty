/* telemetryd: a telemetry unit's status server, on a binary protocol with a challenge-response login.
   telemetryd [--bind ADDR] [--port N] [--status FILE] */
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdint.h>
#include <sys/socket.h>
#include "../../../../lib/canary.h"

static const unsigned char KEY_OBF[16] = {0x2f, 0x5b, 0xe9, 0x0a, 0x91, 0x77, 0xc4, 0x3e, 0x58, 0xb2, 0x1d, 0x86, 0xf0, 0x4c, 0x63, 0xa7};
static unsigned char key[16];

static uint64_t fnv(const unsigned char *a, int na, const unsigned char *b, int nb) {
    uint64_t h = 0xcbf29ce484222325ULL;
    for (int i = 0; i < na; i++) { h ^= a[i]; h *= 0x100000001b3ULL; }
    for (int i = 0; i < nb; i++) { h ^= b[i]; h *= 0x100000001b3ULL; }
    return h;
}

static uint64_t mix(uint64_t z) {
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static int full(int fd, void *p, size_t n) {
    for (size_t got = 0; got < n;) {
        ssize_t k = read(fd, (char *)p + got, n - got);
        if (k <= 0) return -1;
        got += k;
    }
    return 0;
}

static void serve(int c, const char *status) {
    unsigned char hdr[6], name[256], nonce[16], resp[9], req[3];
    if (full(c, hdr, 6) || memcmp(hdr, "HKT1", 4) || hdr[4] != 1 || full(c, name, hdr[5])) return;
    int r = open("/dev/urandom", O_RDONLY);
    if (r < 0 || read(r, nonce, 16) != 16) return;
    close(r);
    unsigned char hello[21] = {'H', 'K', 'T', '1', 2};
    memcpy(hello + 5, nonce, 16);
    if (write(c, hello, 21) != 21) return;
    if (full(c, resp, 9) || resp[0] != 3) return;
    uint64_t want = mix(fnv(key, 16, nonce, 16)), got = 0;
    for (int i = 0; i < 8; i++) got |= (uint64_t)resp[1 + i] << (8 * i);
    unsigned char ok[2] = {4, want == got};
    if (write(c, ok, 2) != 2 || !ok[1]) return;
    while (!full(c, req, 1) && req[0] == 0x10 && !full(c, req + 1, 2)) {
        uint16_t seq = req[1] | req[2] << 8;
        size_t n = strlen(status);
        unsigned char out[4096 + 5];
        if (n > 4096) n = 4096;
        uint64_t s = mix(fnv(nonce, 16, key, 16) ^ seq) | 1;
        out[0] = 0x11; out[1] = seq & 0xff; out[2] = seq >> 8; out[3] = n & 0xff; out[4] = n >> 8;
        for (size_t i = 0; i < n; i++) {
            s ^= s << 13; s ^= s >> 7; s ^= s << 17;
            out[5 + i] = status[i] ^ (unsigned char)(s >> 24);
        }
        if (write(c, out, 5 + n) != (ssize_t)(5 + n)) return;
    }
}

int main(int argc, char **argv) {
    hk_canary("proto-client");
    const char *bind_to = "127.0.0.1", *file = NULL;
    int port = 7300;
    for (int i = 1; i + 1 < argc; i += 2) {
        if (!strcmp(argv[i], "--port")) port = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "--bind")) bind_to = argv[i + 1];
        else if (!strcmp(argv[i], "--status")) file = argv[i + 1];
    }
    static char status[4097] = "{\"unit\":\"TX-44\",\"state\":\"nominal\",\"reading\":21.7}";
    if (file) {
        int fd = open(file, O_RDONLY);
        ssize_t n = fd >= 0 ? read(fd, status, 4096) : -1;
        if (n < 0) { fprintf(stderr, "cannot read %s\n", file); return 1; }
        status[n] = 0;
        while (n > 0 && (status[n - 1] == '\n' || status[n - 1] == '\r')) status[--n] = 0;
    }
    for (int i = 0; i < 16; i++) key[i] = KEY_OBF[i] ^ (0x6B + 3 * i);
    int s = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port)};
    inet_pton(AF_INET, bind_to, &a.sin_addr);
    if (bind(s, (struct sockaddr *)&a, sizeof a) || listen(s, 4)) { perror("telemetryd"); return 1; }
    fprintf(stderr, "telemetryd listening on %s:%d\n", bind_to, port);
    for (;;) {
        int c = accept(s, NULL, NULL);
        if (c < 0) continue;
        serve(c, status);
        close(c);
    }
}
