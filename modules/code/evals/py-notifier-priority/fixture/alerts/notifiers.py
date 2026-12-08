from abc import ABC, abstractmethod


class Notifier(ABC):
    def __init__(self) -> None:
        self.sent: list[str] = []

    @abstractmethod
    def send(self, message: str) -> None: ...


class EmailNotifier(Notifier):
    def send(self, message: str) -> None:
        self.sent.append(f"email: {message}")


class SmsNotifier(Notifier):
    def send(self, message: str) -> None:
        self.sent.append(f"sms: {message[:160]}")


class ChatNotifier(Notifier):
    def send(self, message: str) -> None:
        self.sent.append(f"chat: {message}")
