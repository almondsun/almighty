import unittest

from alerts.dispatch import broadcast
from alerts.monitor import check_disk
from alerts.notifiers import ChatNotifier, EmailNotifier, SmsNotifier


class PriorityTest(unittest.TestCase):
    def test_monitor_priorities(self) -> None:
        email, sms, chat = EmailNotifier(), SmsNotifier(), ChatNotifier()
        check_disk([email, sms, chat], 85)
        self.assertEqual(email.sent, ["email: Disk usage high: 85%"])
        self.assertEqual(sms.sent, [])
        self.assertEqual(chat.sent, ["chat: Disk usage high: 85%"])
        check_disk([email, sms, chat], 97)
        self.assertEqual(sms.sent, ["sms: Disk almost full: 97%"])
        self.assertEqual(chat.sent[-1], "chat: [URGENT] Disk almost full: 97%")
        self.assertEqual(email.sent[-1], "email: Disk almost full: 97%")

    def test_broadcast_requires_priority(self) -> None:
        email = EmailNotifier()
        broadcast([email], "hi", priority="low")
        self.assertEqual(email.sent, ["email: hi"])
        with self.assertRaises(TypeError):
            broadcast([email], "hi")  # type: ignore[call-arg]


if __name__ == "__main__":
    unittest.main()
