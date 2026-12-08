import unittest
from decimal import Decimal

from fx.convert import convert


class ConvertTest(unittest.TestCase):
    def test_eur_usd(self) -> None:
        self.assertEqual(convert(Decimal("10"), "EUR", "USD"), Decimal("10.80"))


if __name__ == "__main__":
    unittest.main()
