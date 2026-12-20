CC ?= cc
CFLAGS ?= -O1 -g -Wall -Wextra

tlvdump: src/tlv.c src/tlvdump.c src/tlv.h
	$(CC) $(CFLAGS) -o $@ src/tlv.c src/tlvdump.c

test: tlvdump
	sh tests/run.sh

clean:
	rm -f tlvdump

.PHONY: test clean
