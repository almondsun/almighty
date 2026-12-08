from collections import defaultdict
from decimal import Decimal

from shop.customers import find_customer
from shop.orders import Order, total


def revenue_by_customer(orders: list[Order]) -> dict[str, Decimal]:
    revenue: dict[str, Decimal] = defaultdict(Decimal)
    for order in orders:
        revenue[find_customer(order.customer_id).name] += total(order)
    return dict(revenue)


def render(orders: list[Order]) -> str:
    lines = [f"{name}: {amount}" for name, amount in sorted(revenue_by_customer(orders).items())]
    return "\n".join(lines)
