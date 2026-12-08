"""Plain-text stock report."""


def stock_report(store):
    lines = [f"{sku:<12}{qty:>6}" for sku, qty in sorted(store.items.items())]
    return "\n".join(["ITEM         QTY", *lines])
