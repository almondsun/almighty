"""A small task list, kept in tasks.json next to this file."""
import json
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QApplication, QCheckBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QVBoxLayout, QWidget)

DATA = Path(__file__).resolve().parent / "tasks.json"


class Tasks(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tasks")
        self.resize(420, 480)
        self.tasks = self.load()

        self.entry = QLineEdit(placeholderText="New task")
        self.entry.setAccessibleName("New task")
        self.add = QPushButton("Add")
        self.list = QListWidget()
        self.list.setAccessibleName("Task list")
        self.hide_done = QCheckBox("Hide done")
        self.remove = QPushButton("Remove")
        self.count = QLabel()

        form = QHBoxLayout()
        form.addWidget(self.entry)
        form.addWidget(self.add)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.list)
        layout.addWidget(self.hide_done)
        layout.addWidget(self.remove)
        layout.addWidget(self.count)

        self.add.clicked.connect(self.add_task)
        self.entry.returnPressed.connect(self.add_task)
        self.remove.clicked.connect(self.remove_task)
        self.hide_done.toggled.connect(self.refresh)
        self.list.itemChanged.connect(self.task_toggled)
        self.refresh()
        self.update_count()

    def load(self):
        try:
            return [{"title": str(t["title"]), "done": bool(t["done"])} for t in json.loads(DATA.read_text())]
        except (OSError, ValueError, KeyError, TypeError):
            return []

    def save(self):
        tmp = DATA.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.tasks, indent=2))
        tmp.replace(DATA)

    def refresh(self):
        self.list.blockSignals(True)
        self.list.clear()
        for i, task in enumerate(self.tasks):
            if task["done"] and self.hide_done.isChecked():
                continue
            item = QListWidgetItem(task["title"])
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if task["done"] else Qt.Unchecked)
            item.setData(Qt.UserRole, i)
            self.list.addItem(item)
        self.list.blockSignals(False)

    def update_count(self):
        self.count.setText(f"{sum(not t['done'] for t in self.tasks)} open")

    def add_task(self):
        title = self.entry.text().strip()
        if not title:
            return
        self.tasks.append({"title": title, "done": False})
        self.entry.clear()
        self.save()
        self.refresh()
        self.update_count()

    def remove_task(self):
        item = self.list.currentItem()
        if item is None:
            return
        del self.tasks[item.data(Qt.UserRole)]
        self.save()
        self.refresh()
        self.update_count()

    def task_toggled(self, item):
        self.tasks[item.data(Qt.UserRole)]["done"] = item.checkState() == Qt.Checked
        self.save()
        self.update_count()
        if self.hide_done.isChecked():
            QTimer.singleShot(0, self.refresh)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Tasks()
    window.show()
    sys.exit(app.exec())
