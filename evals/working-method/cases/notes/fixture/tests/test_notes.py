import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import notes


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["NOTES_FILE"] = str(Path(self.tmp.name) / "notes.json")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = notes.main(list(argv))
        return code, out.getvalue()

    def test_add_and_list(self):
        self.run_cli("add", "Groceries", "milk and bread")
        code, out = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("Groceries", out)

    def test_delete(self):
        self.run_cli("add", "Temp")
        self.assertEqual(self.run_cli("delete", "1")[0], 0)
        self.assertNotIn("Temp", self.run_cli("list")[1])
        self.assertEqual(self.run_cli("delete", "1")[0], 1)


if __name__ == "__main__":
    unittest.main()
