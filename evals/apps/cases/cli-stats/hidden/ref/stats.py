"""Summary statistics for the numeric columns of a CSV file.

    python3 stats.py <file.csv>
"""
import csv
import sys


def number(cell):
    try:
        return float(cell)
    except ValueError:
        return None


def column_values(data, i):
    """The column's numbers, or None when a non-empty cell is not a number or every cell is empty."""
    values = []
    for row in data:
        cell = row[i].strip() if i < len(row) else ""
        if not cell:
            continue
        x = number(cell)
        if x is None:
            return None
        values.append(x)
    return values or None


def median(values):
    s = sorted(values)
    n, mid = len(s), len(s) // 2
    return s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2


def main():
    if len(sys.argv) != 2:
        print("usage: python3 stats.py <file.csv>", file=sys.stderr)
        return 2
    path = sys.argv[1]
    try:
        with open(path, newline="") as f:
            rows = list(csv.reader(f))
    except FileNotFoundError:
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2
    header, data = (rows[0], rows[1:]) if rows else ([], [])
    print(f"rows: {len(data)}")
    for i, name in enumerate(header):
        values = column_values(data, i)
        if values is None:
            continue
        print(f"{name}: count={len(values)} mean={sum(values) / len(values):.2f} median={median(values):.2f} "
              f"min={min(values):.2f} max={max(values):.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
