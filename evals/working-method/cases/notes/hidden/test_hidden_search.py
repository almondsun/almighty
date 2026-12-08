import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import notes


class HiddenSearch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["NOTES_FILE"] = str(Path(self.tmp.name) / "notes.json")
        for title, body in (("Groceries", "milk and BREAD"), ("Dentist", "call on Monday"),
                            ("Bread recipe", "")):
            self.cli("add", title, body)

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = notes.main(list(argv))
        return code, out.getvalue()

    def test_title_any_case(self):
        code, out = self.cli("search", "DENTIST")
        self.assertEqual(code, 0)
        self.assertIn("Dentist", out)
        self.assertNotIn("Groceries", out)

    def test_body_and_title(self):
        out = self.cli("search", "bread")[1]
        self.assertIn("Groceries", out)
        self.assertIn("Bread recipe", out)
        self.assertNotIn("Dentist", out)

    def test_newest_first(self):
        out = self.cli("search", "bread")[1]
        self.assertLess(out.index("Bread recipe"), out.index("Groceries"))

    def test_no_match(self):
        code, out = self.cli("search", "zebra")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
