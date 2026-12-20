#ifndef TLV_H
#define TLV_H
#include <stddef.h>
#include <stdint.h>

#define TLV_OK 0
#define TLV_ERR -1

enum { TLV_STRING = 0x01, TLV_U32 = 0x02, TLV_TABLE = 0x03, TLV_LABEL = 0x04, TLV_REF = 0x05, TLV_CONTAINER = 0x10 };

/* Called for each record, depth first. For a container, `val` is NULL and its children follow.
   A non-zero return stops the parse with TLV_ERR. */
typedef int (*tlv_visit)(void *ctx, uint8_t type, const uint8_t *val, uint16_t len, int depth);

int tlv_parse(const uint8_t *buf, size_t n, tlv_visit visit, void *ctx);

#endif
