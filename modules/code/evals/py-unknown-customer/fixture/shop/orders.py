from dataclasses import dataclass
from decimal import Decimal

from shop.customers import find_customer

DISCOUNTS = {"gold": Decimal("0.10"), "silver": Decimal("0.05"), "standard": Decimal("0")}


@dataclass(frozen=True)
class Order:
    id: int
    customer_id: int
    subtotal: Decimal


def discount(order: Order) -> Decimal:
    customer = find_customer(order.customer_id)
    return (order.subtotal * DISCOUNTS[customer.tier]).quantize(Decimal("0.01"))


def total(order: Order) -> Decimal:
    return order.subtotal - discount(order)
