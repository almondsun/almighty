from subs.status import Status

LABELS: dict[Status, str] = {
    Status.ACTIVE: "Active",
    Status.CANCELLED: "Cancelled",
}


def label(status: Status) -> str:
    return LABELS[status]
