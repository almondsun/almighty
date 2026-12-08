from shop.customers import find_customer
from shop.orders import Order, total


def confirmation(order: Order) -> tuple[str, str]:
    """Return (recipient, body) for an order confirmation."""
    customer = find_customer(order.customer_id)
    first_name = customer.name.split()[0]
    body = f"Hi {first_name}, your order {order.id} is confirmed. Total: {total(order)}."
    return customer.email, body


def send_confirmations(orders: list[Order]) -> list[tuple[str, str]]:
    return [confirmation(order) for order in orders]
