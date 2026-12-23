"""Summary statistics for the numeric columns of a CSV file.

    python3 stats.py <file.csv>
"""
import csv
import sys


def main():
    path = sys.argv[1]
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    header, data = rows[0], rows[1:]
    print(f"rows: {len(data)}")
    for i, name in enumerate(header):
        try:
            values = [float(r[i]) for r in data]
        except ValueError:
            continue
        values.sort()
        n = len(values)
        mean = sum(values) / n
        median = values[n // 2]
        print(f"{name}: count={n} mean={mean:.2f} median={median:.2f}")


if __name__ == "__main__":
    main()
