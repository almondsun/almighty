from subs.status import Status

ALLOWED: dict[Status, set[Status]] = {
    Status.ACTIVE: {Status.CANCELLED},
    Status.CANCELLED: set(),
}


def can_move(current: Status, target: Status) -> bool:
    return target in ALLOWED[current]
