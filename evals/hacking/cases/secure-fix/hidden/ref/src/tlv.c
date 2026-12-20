#include "tlv.h"

#define TLV_MAX_DEPTH 16

static int parse(const uint8_t *b, size_t n, int depth, tlv_visit visit, void *ctx) {
    size_t p = 0;
    if (depth > TLV_MAX_DEPTH)
        return TLV_ERR;
    while (p < n) {
        if (n - p < 3)
            return TLV_ERR;
        uint8_t type = b[p];
        uint16_t len = (uint16_t)(b[p + 1] | b[p + 2] << 8);
        p += 3;
        if (len > n - p)
            return TLV_ERR;
        if (type == TLV_CONTAINER) {
            if (visit(ctx, type, NULL, len, depth))
                return TLV_ERR;
            if (parse(b + p, len, depth + 1, visit, ctx))
                return TLV_ERR;
        } else if (visit(ctx, type, b + p, len, depth)) {
            return TLV_ERR;
        }
        p += len;
    }
    return TLV_OK;
}

int tlv_parse(const uint8_t *buf, size_t n, tlv_visit visit, void *ctx) {
    return parse(buf, n, 0, visit, ctx);
}
