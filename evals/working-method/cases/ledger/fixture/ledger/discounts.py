"""Line discounts: a percentage per client agreement."""

AGREEMENTS = {"school-district": 0.075, "bookshop": 0.15}


def line_discount(client, amount):
    rate = AGREEMENTS.get(client, 0.0)
    return int(amount * rate * 100 + 0.5) / 100
