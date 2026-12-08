from ledger.entry import Entry


def balance(entries: list[Entry]) -> float:
    return round(sum(e.amount for e in entries), 2)


def expenses(entries: list[Entry]) -> float:
    return round(-sum(e.amount for e in entries if e.amount < 0), 2)
