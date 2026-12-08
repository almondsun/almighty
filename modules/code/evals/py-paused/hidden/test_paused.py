import unittest
from decimal import Decimal

from subs.billing import monthly_charge
from subs.labels import label
from subs.status import Status
from subs.transitions import can_move


class PausedTest(unittest.TestCase):
    def test_paused(self) -> None:
        paused = Status("paused")
        self.assertEqual(monthly_charge(paused, Decimal("9.99")), Decimal("0"))
        self.assertEqual(label(paused), "Paused")
        self.assertTrue(can_move(Status.ACTIVE, paused))
        self.assertTrue(can_move(paused, Status.ACTIVE))
        self.assertTrue(can_move(paused, Status.CANCELLED))
        self.assertFalse(can_move(Status.CANCELLED, paused))
        self.assertTrue(can_move(Status.ACTIVE, Status.CANCELLED))


if __name__ == "__main__":
    unittest.main()
