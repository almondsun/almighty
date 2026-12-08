"""python3 -m ledger.cli <invoice.json>: print an invoice."""

import json
import sys

from .invoice import build, render


def main(argv):
    spec = json.loads(open(argv[0]).read())
    print(render(build(spec["client"], [tuple(l) for l in spec["lines"]], spec.get("currency", "USD"))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
