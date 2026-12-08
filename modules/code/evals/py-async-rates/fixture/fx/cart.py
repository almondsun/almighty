from decimal import Decimal

from fx.convert import convert


def cart_total(items: list[tuple[Decimal, str]], target: str) -> Decimal:
    return sum((convert(price, currency, target) for price, currency in items), Decimal("0"))
