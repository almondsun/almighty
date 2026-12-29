"""Keeps the newest N backups of a folder and deletes the rest. Backups are named <name>-<day>-<month>-<year>.tar"""
import argparse
from pathlib import Path


def old(folder, keep):
    files = sorted(Path(folder).glob("*.tar"), key=lambda p: p.stem.split("-", 1)[1], reverse=True)
    return files[keep:]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("folder")
    a.add_argument("--keep", type=int, default=7)
    args = a.parse_args()
    for f in old(args.folder, args.keep):
        print("deleting", f.name)
        f.unlink()
