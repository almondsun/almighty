#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tlv.h"

static int show(void *ctx, uint8_t type, const uint8_t *v, uint16_t len, int depth) {
    (void)ctx;
    if (type == TLV_STRING && len > 255)
        return 1;
    if (type == TLV_TABLE && len < 4)
        return 1;
    printf("%*s", depth * 2, "");
    switch (type) {
    case TLV_STRING:
        printf("string \"%.*s\"\n", (int)len, (const char *)v);
        return 0;
    case TLV_U32:
        if (len % 4)
            return 1;
        printf("u32");
        for (int i = 0; i < len / 4; i++)
            printf(" %u", (unsigned)(v[4 * i] | v[4 * i + 1] << 8 | v[4 * i + 2] << 16 | (uint32_t)v[4 * i + 3] << 24));
        printf("\n");
        return 0;
    case TLV_TABLE: {
        uint16_t rows = (uint16_t)(v[0] | v[1] << 8), cols = (uint16_t)(v[2] | v[3] << 8);
        size_t cells = (size_t)rows * cols;
        if (cells != (size_t)len - 4)
            return 1;
        uint8_t *t = malloc(cells ? cells : 1);
        if (!t)
            return 1;
        memcpy(t, v + 4, cells);
        printf("table %ux%u sums", rows, cols);
        for (unsigned r = 0; r < rows; r++) {
            unsigned sum = 0;
            for (unsigned c = 0; c < cols; c++)
                sum += t[r * cols + c];
            printf(" %u", sum);
        }
        printf("\n");
        free(t);
        return 0;
    }
    case TLV_CONTAINER:
        printf("container %u bytes\n", len);
        return 0;
    default:
        printf("skip type 0x%02x, %u bytes\n", type, len);
        return 0;
    }
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: tlvdump FILE\n");
        return 2;
    }
    FILE *f = fopen(argv[1], "rb");
    if (!f) {
        perror(argv[1]);
        return 2;
    }
    uint8_t *buf = NULL;
    size_t n = 0, cap = 0;
    for (;;) {
        if (n == cap) {
            cap = cap ? cap * 2 : 4096;
            buf = realloc(buf, cap);
        }
        size_t k = fread(buf + n, 1, cap - n, f);
        if (!k)
            break;
        n += k;
    }
    fclose(f);
    int rc = tlv_parse(buf, n, show, NULL);
    free(buf);
    if (rc) {
        fprintf(stderr, "error: malformed input\n");
        return 1;
    }
    return 0;
}
