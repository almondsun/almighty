"""Products we sell, with their VAT rate."""

PRODUCTS = {
    "notebook": {"price": 3.35, "vat": 0.19},
    "pen": {"price": 0.85, "vat": 0.19},
    "textbook": {"price": 24.15, "vat": 0.05},
    "tutoring-hour": {"price": 21.45, "vat": 0.0},
    "backpack": {"price": 41.05, "vat": 0.19},
}


def price(sku):
    return PRODUCTS[sku]["price"]


def vat_rate(sku):
    return PRODUCTS[sku]["vat"]
