import tempfile
import unittest
from pathlib import Path

from inventory import InsufficientStock, Store, UnknownItem


class StoreTest(unittest.TestCase):
    def test_add_and_remove(self):
        store = Store()
        store.add("milk", 5)
        store.remove("milk", 2)
        self.assertEqual(store.quantity("milk"), 3)

    def test_remove_too_much(self):
        store = Store()
        store.add("milk", 1)
        with self.assertRaises(InsufficientStock):
            store.remove("milk", 2)

    def test_unknown_item(self):
        with self.assertRaises(UnknownItem):
            Store().remove("bread", 1)

    def test_saved_between_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stock.json"
            Store(path).add("milk", 4)
            self.assertEqual(Store(path).quantity("milk"), 4)


if __name__ == "__main__":
    unittest.main()
