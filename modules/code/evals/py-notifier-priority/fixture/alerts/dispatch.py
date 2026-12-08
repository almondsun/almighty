from alerts.notifiers import Notifier


def broadcast(notifiers: list[Notifier], message: str) -> None:
    for notifier in notifiers:
        notifier.send(message)
