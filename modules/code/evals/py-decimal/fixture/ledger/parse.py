import csv
from datetime import date
from io import StringIO

from ledger.entry import Entry


def from_csv(text: str) -> list[Entry]:
    reader = csv.DictReader(StringIO(text))
    return [Entry(date.fromisoformat(r["day"]), r["description"], float(r["amount"])) for r in reader]
