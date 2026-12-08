import unittest
from decimal import Decimal

from shop.orders import Order, total


class OrdersTest(unittest.TestCase):
    def test_gold_discount(self) -> None:
        self.assertEqual(total(Order(1, 1, Decimal("100.00"))), Decimal("90.00"))

    def test_standard_no_discount(self) -> None:
        self.assertEqual(total(Order(2, 2, Decimal("50.00"))), Decimal("50.00"))


if __name__ == "__main__":
    unittest.main()
