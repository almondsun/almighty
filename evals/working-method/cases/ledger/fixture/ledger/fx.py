"""Conversion for foreign clients."""

import math

RATES = {"USD": 1.0, "EUR": 0.915, "GBP": 0.785}


def convert(amount, currency):
    return math.floor(amount * RATES[currency] * 100) / 100
