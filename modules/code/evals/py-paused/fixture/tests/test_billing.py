import unittest
from decimal import Decimal

from subs.billing import monthly_charge
from subs.status import Status


class BillingTest(unittest.TestCase):
    def test_active_pays(self) -> None:
        self.assertEqual(monthly_charge(Status.ACTIVE, Decimal("9.99")), Decimal("9.99"))


if __name__ == "__main__":
    unittest.main()
