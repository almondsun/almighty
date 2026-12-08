"""Stock kept per item (SKU), saved as JSON."""

import json
from pathlib import Path


class UnknownItem(KeyError):
    pass


class InsufficientStock(ValueError):
    pass


class Store:
    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.items = {}
        if self.path and self.path.exists():
            self.items = json.loads(self.path.read_text())

    def add(self, sku, qty):
        if qty <= 0:
            raise ValueError("quantity must be positive")
        self.items[sku] = self.items.get(sku, 0) + qty
        self._save()

    def remove(self, sku, qty):
        if sku not in self.items:
            raise UnknownItem(sku)
        if qty <= 0:
            raise ValueError("quantity must be positive")
        if self.items[sku] < qty:
            raise InsufficientStock(f"{sku}: have {self.items[sku]}, need {qty}")
        self.items[sku] -= qty
        self._save()

    def quantity(self, sku):
        return self.items.get(sku, 0)

    def _save(self):
        if self.path:
            self.path.write_text(json.dumps(self.items, indent=1))
