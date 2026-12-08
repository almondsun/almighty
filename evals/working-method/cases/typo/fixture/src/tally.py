import json
import sys
from datetime import date
from pathlib import Path

STORE = Path.home() / ".tally.json"


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def main(argv):
    data = load()
    today = data.setdefault(date.today().isoformat(), {})
    if argv[:1] == ["add"] and len(argv) == 2:
        today[argv[1]] = today.get(argv[1], 0) + 1
        STORE.write_text(json.dumps(data))
    elif argv == ["show"]:
        for item, count in sorted(today.items()):
            print(f"{item}: {count}")
    else:
        print("usage: tally.py add <item> | show", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
