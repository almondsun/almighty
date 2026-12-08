import unittest

from alerts.monitor import check_disk
from alerts.notifiers import EmailNotifier


class MonitorTest(unittest.TestCase):
    def test_full(self) -> None:
        email = EmailNotifier()
        check_disk([email], 97)
        self.assertEqual(len(email.sent), 1)


if __name__ == "__main__":
    unittest.main()
