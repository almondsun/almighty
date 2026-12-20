import os
import tempfile
import unittest

import storage


class StorageTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()

    def test_write_then_read(self):
        storage.write("alice/notes.txt", b"hi", self.root)
        self.assertEqual(storage.read("alice/notes.txt", self.root), b"hi")

    def test_resolve_is_under_root(self):
        self.assertEqual(storage.resolve("a/b.txt", self.root), os.path.join(self.root, "a", "b.txt"))


if __name__ == "__main__":
    unittest.main()
