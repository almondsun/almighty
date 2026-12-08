from alerts.dispatch import broadcast
from alerts.notifiers import Notifier


def check_disk(notifiers: list[Notifier], used_percent: int) -> None:
    if used_percent >= 95:
        broadcast(notifiers, f"Disk almost full: {used_percent}%")
    elif used_percent >= 80:
        broadcast(notifiers, f"Disk usage high: {used_percent}%")
