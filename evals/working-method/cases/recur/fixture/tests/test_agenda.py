import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import agenda


class AgendaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["AGENDA_FILE"] = str(Path(self.tmp.name) / "agenda.json")

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            agenda.main(list(argv))
        return out.getvalue()

    def test_add_and_show(self):
        self.cli("add", "2026-03-02", "Dentist")
        self.cli("add", "2026-04-01", "Taxes")
        self.assertEqual(self.cli("show", "2026-03-01", "2026-03-31"), "2026-03-02  Dentist\n")


if __name__ == "__main__":
    unittest.main()
