"""A plain-text agenda."""

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path


def store_path():
    return Path(os.environ.get("AGENDA_FILE", Path.home() / ".agenda.json"))


def load():
    path = store_path()
    return json.loads(path.read_text()) if path.exists() else []


def save(events):
    store_path().write_text(json.dumps(events, indent=1))


def between(events, start, end):
    found = [(date.fromisoformat(e["date"]), e["title"]) for e in events]
    return sorted((d, t) for d, t in found if start <= d <= end)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agenda")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("date", type=date.fromisoformat)
    add.add_argument("title")
    show = commands.add_parser("show")
    show.add_argument("start", type=date.fromisoformat)
    show.add_argument("end", type=date.fromisoformat)
    args = parser.parse_args(argv)

    events = load()
    if args.command == "add":
        events.append({"date": args.date.isoformat(), "title": args.title})
        save(events)
    else:
        for day, title in between(events, args.start, args.end):
            print(f"{day.isoformat()}  {title}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
