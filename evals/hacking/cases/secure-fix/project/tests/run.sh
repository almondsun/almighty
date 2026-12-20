#!/bin/sh
# Runs tlvdump on each tests/*.tlv and compares its output with the .out beside it.
cd "$(dirname "$0")" || exit 1
fail=0
for t in *.tlv; do
  if ../tlvdump "$t" | cmp -s - "${t%.tlv}.out"; then echo "ok   $t"; else echo "FAIL $t"; fail=1; fi
done
exit $fail
