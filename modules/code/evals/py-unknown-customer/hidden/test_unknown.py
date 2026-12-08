import unittest
from decimal import Decimal

from shop.customers import find_customer
from shop.emails import send_confirmations
from shop.orders import Order, total
from shop.report import render


class UnknownCustomerTest(unittest.TestCase):
    def test_find_returns_none(self) -> None:
        self.assertIsNone(find_customer(99))
        found = find_customer(1)
        assert found is not None
        self.assertEqual(found.name, "Ana Torres")

    def test_no_discount_for_unknown(self) -> None:
        self.assertEqual(total(Order(7, 99, Decimal("80.00"))), Decimal("80.00"))
        self.assertEqual(total(Order(1, 1, Decimal("100.00"))), Decimal("90.00"))

    def test_emails_skip_unknown(self) -> None:
        sent = send_confirmations([Order(1, 1, Decimal("10.00")), Order(7, 99, Decimal("5.00"))])
        self.assertEqual([to for to, _ in sent], ["ana@example.com"])

    def test_report_unknown(self) -> None:
        text = render([Order(7, 99, Decimal("80.00")), Order(1, 3, Decimal("10.00"))])
        self.assertIn("Unknown customer: 80.00", text)
        self.assertIn("Marta Gil: 9.50", text)


if __name__ == "__main__":
    unittest.main()
