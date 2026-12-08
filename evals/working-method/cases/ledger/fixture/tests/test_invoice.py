import unittest

from ledger.invoice import build, render


class InvoiceTest(unittest.TestCase):
    def test_plain_client(self):
        inv = build("walk-in", [("tutoring-hour", 2)])
        self.assertEqual(inv["total"], 42.90)

    def test_render_has_total(self):
        self.assertIn("Total USD", render(build("walk-in", [("pen", 1)])))


if __name__ == "__main__":
    unittest.main()
