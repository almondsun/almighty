"""VAT per line."""

from .catalog import vat_rate
from .money import cents


def line_vat(sku, taxable):
    return cents(taxable * vat_rate(sku))
