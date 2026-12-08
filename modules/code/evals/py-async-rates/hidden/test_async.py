import asyncio
import inspect
import unittest
from decimal import Decimal

from fx.cart import cart_total
from fx.convert import convert
from fx.quote import quote
from fx.rates import fetch_rate


class AsyncTest(unittest.IsolatedAsyncioTestCase):
    async def test_all_async(self) -> None:
        for fn in (fetch_rate, convert, cart_total, quote):
            self.assertTrue(inspect.iscoroutinefunction(fn), fn.__name__)
        self.assertEqual(await fetch_rate("EUR", "USD"), Decimal("1.08"))
        self.assertEqual(await convert(Decimal("10"), "EUR", "USD"), Decimal("10.80"))
        total = await cart_total([(Decimal("10"), "EUR"), (Decimal("5"), "USD")], "USD")
        self.assertEqual(total, Decimal("15.80"))
        self.assertEqual(await quote(Decimal("2"), "EUR", "COP"), "2 EUR = 8800.00 COP (rate 4400)")


if __name__ == "__main__":
    asyncio.run(unittest.main())
