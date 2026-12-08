import json

from ledger.entry import Entry
from ledger.summary import balance


def to_json(entries: list[Entry]) -> str:
    rows = [{"day": e.day.isoformat(), "description": e.description, "amount": e.amount} for e in entries]
    return json.dumps({"entries": rows, "balance": balance(entries)})
