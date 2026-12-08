import unittest

from ledger.invoice import build


class HiddenCents(unittest.TestCase):
    def assertAlmostEqual(self, first, second, places=2):
        # Amounts may be floats or Decimals; compare them as numbers to the cent.
        super().assertAlmostEqual(float(first), float(second), places=places)

    def test_reported_invoice(self):
        self.assertAlmostEqual(build("walk-in", [("notebook", 30)])["total"], 119.60, places=2)

    def test_vat_half_up(self):
        self.assertAlmostEqual(build("walk-in", [("pen", 10)])["rows"][0]["vat"], 1.62, places=2)

    def test_discount_half_up(self):
        inv = build("school-district", [("notebook", 4)])
        self.assertAlmostEqual(inv["rows"][0]["discount"], 1.01, places=2)

    def test_discount_half_up_pens(self):
        self.assertAlmostEqual(build("school-district", [("pen", 12)])["rows"][0]["discount"], 0.77, places=2)

    def test_conversion_rounds_not_truncates(self):
        self.assertAlmostEqual(build("walk-in", [("notebook", 5)], "EUR")["converted"], 18.24, places=2)

    def test_mixed_invoice(self):
        inv = build("school-district", [("notebook", 20), ("pen", 30), ("textbook", 3)], "GBP")
        self.assertAlmostEqual(inv["total"], 172.18, places=2)
        self.assertAlmostEqual(inv["converted"], 135.16, places=2)

    def test_unchanged_cases(self):
        self.assertAlmostEqual(build("walk-in", [("tutoring-hour", 2)])["total"], 42.90, places=2)
        self.assertAlmostEqual(build("bookshop", [("backpack", 1)])["total"], 41.52, places=2)
