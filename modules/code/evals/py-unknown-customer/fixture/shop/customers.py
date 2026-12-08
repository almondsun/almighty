from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    id: int
    name: str
    email: str
    tier: str = "standard"


_CUSTOMERS: dict[int, Customer] = {
    1: Customer(1, "Ana Torres", "ana@example.com", "gold"),
    2: Customer(2, "Luis Pérez", "luis@example.com"),
    3: Customer(3, "Marta Gil", "marta@example.com", "silver"),
}


def find_customer(customer_id: int) -> Customer:
    return _CUSTOMERS[customer_id]
