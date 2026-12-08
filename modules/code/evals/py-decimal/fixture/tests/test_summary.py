import unittest
from datetime import date

from ledger.entry import Entry
from ledger.summary import balance


class SummaryTest(unittest.TestCase):
    def test_balance(self) -> None:
        entries = [Entry(date(2026, 1, 1), "pay", 1000), Entry(date(2026, 1, 2), "rent", -400)]
        self.assertEqual(balance(entries), 600)


if __name__ == "__main__":
    unittest.main()
