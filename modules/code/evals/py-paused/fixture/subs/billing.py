from decimal import Decimal
from typing import assert_never

from subs.status import Status


def monthly_charge(status: Status, price: Decimal) -> Decimal:
    match status:
        case Status.ACTIVE:
            return price
        case Status.CANCELLED:
            return Decimal("0")
        case _:
            assert_never(status)
