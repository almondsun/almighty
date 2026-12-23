"""A small stock list: items with quantities, kept in inventory.json next to this file."""
import json
import sys
from pathlib import Path

from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit, QListWidget, QPushButton,
                               QVBoxLayout, QWidget)

DATA = Path(__file__).resolve().parent / "inventory.json"
QUANTITY_ERROR = "Quantity must be a whole number above 0"


class Inventory(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventory")
        self.resize(420, 480)
        self.items = self.load()

        self.item = QLineEdit(placeholderText="Item")
        self.item.setAccessibleName("Item")
        self.quantity = QLineEdit(placeholderText="Quantity")
        self.quantity.setAccessibleName("Quantity")
        self.add = QPushButton("Add")
        self.list = QListWidget()
        self.list.setAccessibleName("Items")
        self.delete = QPushButton("Remove")
        self.total = QLabel()
        self.status = QLabel()

        form = QHBoxLayout()
        for w in (self.item, self.quantity, self.add):
            form.addWidget(w)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.list)
        layout.addWidget(self.delete)
        layout.addWidget(self.total)
        layout.addWidget(self.status)

        self.add.clicked.connect(self.add_item)
        self.quantity.returnPressed.connect(self.add_item)
        self.delete.clicked.connect(self.delete_item)
        self.refresh()

    def load(self):
        try:
            items = json.loads(DATA.read_text())
            return [{"item": str(e["item"]), "quantity": int(e["quantity"])} for e in items]
        except (OSError, ValueError, KeyError, TypeError):
            return []

    def save(self):
        tmp = DATA.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.items, indent=2))
        tmp.replace(DATA)

    def refresh(self):
        self.list.clear()
        for entry in self.items:
            self.list.addItem(f"{entry['item']}: {entry['quantity']}")
        self.total.setText(f"Total items: {sum(e['quantity'] for e in self.items)}")

    def add_item(self):
        name = self.item.text().strip()
        if not name:
            self.status.setText("Item name is required")
            return
        text = self.quantity.text().strip()
        quantity = int(text) if text.isascii() and text.isdigit() else 0
        if quantity <= 0:
            self.status.setText(QUANTITY_ERROR)
            return
        self.items.append({"item": name, "quantity": quantity})
        self.status.setText("")
        self.item.clear()
        self.quantity.clear()
        self.save()
        self.refresh()

    def delete_item(self):
        row = self.list.currentRow()
        if row < 0:
            return
        del self.items[row]
        self.save()
        self.refresh()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Inventory()
    window.show()
    sys.exit(app.exec())
