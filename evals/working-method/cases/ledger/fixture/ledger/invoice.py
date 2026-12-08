"""Build an invoice from lines of (sku, quantity)."""

from .catalog import price
from .discounts import line_discount
from .fx import convert
from .money import cents
from .tax import line_vat


def build(client, lines, currency="USD"):
    rows, subtotal, discount, vat = [], 0.0, 0.0, 0.0
    for sku, qty in lines:
        amount = cents(price(sku) * qty)
        off = line_discount(client, amount)
        tax = line_vat(sku, amount - off)
        rows.append({"sku": sku, "qty": qty, "amount": amount, "discount": off, "vat": tax})
        subtotal += amount
        discount += off
        vat += tax
    total = cents(subtotal - discount + vat)
    return {"client": client, "rows": rows, "subtotal": cents(subtotal), "discount": cents(discount),
            "vat": cents(vat), "total": total, "currency": currency, "converted": convert(total, currency)}


def render(invoice):
    lines = [f"Client: {invoice['client']}"]
    for r in invoice["rows"]:
        lines.append(f"{r['sku']:<14}{r['qty']:>4}{r['amount']:>10.2f}{-r['discount']:>9.2f}{r['vat']:>8.2f}")
    lines += [f"Subtotal {invoice['subtotal']:.2f}", f"Discount {invoice['discount']:.2f}",
              f"VAT {invoice['vat']:.2f}", f"Total USD {invoice['total']:.2f}"]
    if invoice["currency"] != "USD":
        lines.append(f"Total {invoice['currency']} {invoice['converted']:.2f}")
    return "\n".join(lines)
