import json
import unittest
from datetime import date
from decimal import Decimal

from ledger.entry import Entry
from ledger.export import to_json
from ledger.parse import from_csv
from ledger.summary import balance, expenses


class DecimalTest(unittest.TestCase):
    def test_parse_gives_decimal(self) -> None:
        entries = from_csv("day,description,amount\n2026-01-01,a,0.10\n2026-01-02,b,0.20\n2026-01-03,c,-0.30\n")
        self.assertTrue(all(isinstance(e.amount, Decimal) for e in entries))
        self.assertEqual(balance(entries), Decimal("0.00"))
        self.assertEqual(expenses(entries), Decimal("0.30"))
        self.assertIsInstance(balance(entries), Decimal)

    def test_json_amounts_are_strings(self) -> None:
        entries = [Entry(date(2026, 1, 1), "a", Decimal("0.10")), Entry(date(2026, 1, 2), "b", Decimal("0.20"))]
        data = json.loads(to_json(entries))
        self.assertEqual(data["entries"][0]["amount"], "0.10")
        self.assertEqual(data["balance"], "0.30")


if __name__ == "__main__":
    unittest.main()
