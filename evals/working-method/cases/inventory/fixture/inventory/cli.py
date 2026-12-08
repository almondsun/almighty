"""Command line: python3 -m inventory.cli <file> add|remove <sku> <qty> | report"""

import sys

from .report import stock_report
from .store import InsufficientStock, Store, UnknownItem


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    store, command, args = Store(argv[0]), argv[1], argv[2:]
    try:
        if command in ("add", "remove") and len(args) == 2:
            getattr(store, command)(args[0], int(args[1]))
        elif command == "report" and not args:
            print(stock_report(store))
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except (InsufficientStock, UnknownItem, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
