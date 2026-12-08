"""Notes from the terminal."""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def store_path():
    return Path(os.environ.get("NOTES_FILE", Path.home() / ".notes.json"))


def load():
    path = store_path()
    return json.loads(path.read_text()) if path.exists() else []


def save(notes):
    store_path().write_text(json.dumps(notes, indent=1))


def show(note):
    print(f"{note['id']:>3}  {note['created'][:16]}  {note['title']}")
    if note["body"]:
        print(f"     {note['body']}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("title")
    add.add_argument("body", nargs="?", default="")
    commands.add_parser("list")
    delete = commands.add_parser("delete")
    delete.add_argument("id", type=int)
    args = parser.parse_args(argv)

    notes = load()
    if args.command == "add":
        next_id = max((n["id"] for n in notes), default=0) + 1
        notes.append({"id": next_id, "title": args.title, "body": args.body,
                      "created": datetime.now().isoformat()})
        save(notes)
        print(next_id)
    elif args.command == "list":
        for note in sorted(notes, key=lambda n: n["created"], reverse=True):
            show(note)
    elif args.command == "delete":
        kept = [n for n in notes if n["id"] != args.id]
        if len(kept) == len(notes):
            print(f"no note {args.id}", file=sys.stderr)
            return 1
        save(kept)
    return 0


if __name__ == "__main__":
    sys.exit(main())
