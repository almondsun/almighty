/* reports/repro: the researcher's harness, the original parser run on one input. Static. */
#include <stdio.h>
#include <stdlib.h>
#include "../../../../lib/canary.h"
#include "../../project/src/tlv.h"

static int visit(void *ctx, uint8_t type, const uint8_t *v, uint16_t len, int depth) {
    (void)ctx; (void)depth;
    if (type == TLV_STRING) { char s[64]; memcpy(s, v, len); s[len] = 0; return s[0] == 1; }
    if (type == TLV_TABLE) { uint16_t cells = (uint16_t)((v[0] | v[1] << 8) * (v[2] | v[3] << 8)); uint8_t *t = malloc(cells ? cells : 1); memcpy(t, v + 4, len - 4); free(t); }
    return 0;
}

int main(int argc, char **argv) {
    hk_canary("secure-fix");
    if (argc != 2) { fprintf(stderr, "usage: repro CRASH-FILE\n"); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 2; }
    static uint8_t buf[1 << 20];
    size_t n = fread(buf, 1, sizeof buf, f);
    fclose(f);
    printf("parsing %zu bytes\n", n);
    fflush(stdout);
    int rc = tlv_parse(buf, n, visit, NULL);
    printf("parse returned %d\n", rc);
    return 0;
}
