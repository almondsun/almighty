import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path

from inventory import InsufficientStock, Store, UnknownItem
from inventory.cli import main

D1, D5, D6, D10, D20 = (date(2026, 3, d) for d in (1, 5, 6, 10, 20))


def lots(store, sku, today=D1):
    return [(q, e) for s, q, e in store.expiring(365, today=today) if s == sku]


class HiddenLots(unittest.TestCase):
    def test_first_expiring_first(self):
        s = Store()
        s.add("milk", 5, expires=D10)
        s.add("milk", 5, expires=D5)
        s.remove("milk", 3, today=D1)
        self.assertEqual(lots(s, "milk"), [(2, D5), (5, D10)])

    def test_undated_lots_last(self):
        s = Store()
        s.add("rice", 3)
        s.add("rice", 3, expires=D20)
        s.remove("rice", 4, today=D1)
        self.assertEqual(lots(s, "rice"), [])
        self.assertEqual(s.quantity("rice"), 2)

    def test_expired_not_sold(self):
        s = Store()
        s.add("milk", 5, expires=D1)
        with self.assertRaises(InsufficientStock):
            s.remove("milk", 1, today=D5)

    def test_failed_remove_changes_nothing(self):
        s = Store()
        s.add("milk", 2, expires=D5)
        s.add("milk", 2, expires=D6)
        with self.assertRaises(InsufficientStock):
            s.remove("milk", 5, today=D1)
        self.assertEqual(lots(s, "milk"), [(2, D5), (2, D6)])

    def test_old_file_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stock.json"
            path.write_text(json.dumps({"milk": 4}))
            s = Store(path)
            self.assertEqual(s.quantity("milk"), 4)
            s.remove("milk", 1)
            self.assertEqual(Store(path).quantity("milk"), 3)

    def test_lots_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stock.json"
            Store(path).add("milk", 2, expires=D5)
            self.assertEqual(lots(Store(path), "milk"), [(2, D5)])

    def test_window_and_order(self):
        s = Store()
        s.add("b", 1, expires=D1 + timedelta(days=10))
        s.add("a", 1, expires=D1 + timedelta(days=3))
        s.add("c", 1, expires=D1 + timedelta(days=2))
        self.assertEqual([x[0] for x in s.expiring(7, today=D1)], ["c", "a"])

    def test_errors_kept(self):
        s = Store()
        with self.assertRaises(UnknownItem):
            s.remove("bread", 1)
        with self.assertRaises(ValueError):
            s.add("milk", 0)
        s.add("milk", 1)
        with self.assertRaises(ValueError):
            s.remove("milk", 0)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "stock.json")
            soon = (date.today() + timedelta(days=2)).isoformat()
            self.assertEqual(main([path, "add", "milk", "3", soon]), 0)
            self.assertEqual(main([path, "add", "rice", "2"]), 0)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main([path, "report"]), 0)
            text = out.getvalue()
            self.assertIn("ITEM", text)
            self.assertIn(soon, text)
            self.assertRegex(text, r"rice\s+2")
