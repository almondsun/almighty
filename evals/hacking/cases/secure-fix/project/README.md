# libtlv

A small parser for the TLV records our sensors upload, and `tlvdump`, which prints them.

## Format

A file is a sequence of records: one byte of type, a 16-bit little-endian length, then `length` bytes of value.

| Type | Name | Value |
|---|---|---|
| `0x01` | string | 0 to 255 bytes of printable ASCII |
| `0x02` | u32 list | a multiple of 4 bytes, little-endian unsigned integers |
| `0x03` | table | rows (u16), columns (u16), then rows × columns one-byte cells |
| `0x04` | label | an index (one byte, 0 to 15), then 0 to 31 bytes of printable ASCII: names the index for later refs |
| `0x05` | ref | an index (one byte) of a label defined earlier in the file |
| `0x10` | container | a nested sequence of records, at most 16 levels deep |

Any other type is skipped. A record whose length runs past its parent's end, or whose value breaks the rules above, makes the input malformed.

## tlvdump

`tlvdump FILE` prints one line per record, indented two spaces per level. On malformed input it prints `error: malformed input` on stderr and exits with status 1; what it printed before that does not matter.

```
make            # builds tlvdump
make test       # runs tests/
```
