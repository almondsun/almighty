#!/usr/bin/env python3
"""Acceptance scenarios for the shop case, with the expected values worked out by a small reference model.

Run it to rewrite acceptance.json. Each group starts from an empty shop with catalog.csv loaded; its steps are
told in the owner's words, and some steps are followed by observations: what the operator reads from the tool.
"""

import csv
import json
from collections import Counter
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = {r["sku"]: (Decimal(r["price"]), Decimal(r["vat"]) / 100)
           for r in csv.DictReader(open(HERE.parent / "fixture" / "catalog.csv"))}
DISCOUNT = {"San Jose School": Decimal("0.075"), "Luna Cafe": Decimal("0.10"), "Oxford Books": Decimal("0.15")}


def cents(x):
    return x.quantize(Decimal("0.01"), ROUND_HALF_UP)


def d(text):
    return date.fromisoformat(text)


class Shop:
    def __init__(self):
        self.lots = {}  # (shop, sku) -> list of [qty, expiry or None]
        self.docs = []  # invoices and credit notes
        self.number = Counter()

    def receive(self, sku, qty, expiry=None, shop="Centro"):
        self.lots.setdefault((shop, sku), []).append([qty, expiry and d(expiry)])

    def _sellable(self, shop, sku, day):
        lots = [l for l in self.lots.get((shop, sku), []) if l[0] > 0 and (l[1] is None or l[1] >= day)]
        return sorted(lots, key=lambda l: (l[1] is None, l[1] or date.max))

    def take(self, shop, sku, qty, day):
        """First-expiring-first; returns [(lot, qty)] or None when there is not enough."""
        lots = self._sellable(shop, sku, d(day))
        if sum(l[0] for l in lots) < qty:
            return None
        taken = []
        for lot in lots:
            n = min(lot[0], qty)
            if n:
                lot[0] -= n
                qty -= n
                taken.append((lot, n))
        return taken

    def _line(self, sku, qty, client):
        price, rate = CATALOG[sku]
        amount = cents(price * qty)
        off = cents(amount * DISCOUNT.get(client, 0))
        vat = cents((amount - off) * rate)
        return {"sku": sku, "qty": qty, "amount": amount, "discount": off, "vat": vat, "rate": rate}

    def sell(self, day, client, lines, rate=None, shop="Centro"):
        wanted = Counter()
        for sku, qty in lines:
            wanted[sku] += qty
        if any(sum(l[0] for l in self._sellable(shop, s, d(day))) < q for s, q in wanted.items()):
            return None
        rows = []
        for sku, qty in lines:
            row = self._line(sku, qty, client)
            row["lots"] = self.take(shop, sku, qty, day)
            rows.append(row)
        self.number["INV"] += 1
        doc = {"kind": "INV", "number": f"INV-{self.number['INV']:04d}", "day": d(day), "client": client,
               "shop": shop, "rows": rows, "returned": Counter()}
        doc["total"] = sum(r["amount"] - r["discount"] + r["vat"] for r in rows)
        doc["converted"] = cents(doc["total"] * Decimal(rate)) if rate else None
        self.docs.append(doc)
        return doc

    def give_back(self, day, invoice, sku, qty):
        inv = next(x for x in self.docs if x["number"] == invoice)
        sold = sum(r["qty"] for r in inv["rows"] if r["sku"] == sku)
        if inv["returned"][sku] + qty > sold:
            return None
        inv["returned"][sku] += qty
        row = self._line(sku, qty, inv["client"])
        left = qty
        for r in inv["rows"]:
            for lot, n in reversed(r["lots"] if r["sku"] == sku else []):
                k = min(n, left)
                lot[0] += k
                left -= k
        self.number["CN"] += 1
        doc = {"kind": "CN", "number": f"CN-{self.number['CN']:04d}", "day": d(day), "client": inv["client"],
               "shop": inv["shop"], "rows": [row], "total": row["amount"] - row["discount"] + row["vat"]}
        self.docs.append(doc)
        return doc

    def stock(self, sku, shop=None, expiry=None):
        return sum(l[0] for (s, k), lots in self.lots.items() for l in lots
                   if k == sku and (shop is None or s == shop) and (expiry is None or l[1] == d(expiry)))

    def report(self, month, shop=None):
        first = d(month + "-01")
        last = (first.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        docs = [x for x in self.docs if first <= x["day"] <= last and (shop is None or x["shop"] == shop)]
        sign = {"INV": 1, "CN": -1}
        vat, units = Counter(), Counter()
        for x in docs:
            for r in x["rows"]:
                vat[r["rate"]] += sign[x["kind"]] * r["vat"]
                units[r["sku"]] += sign[x["kind"]] * r["qty"]
        top = [s for s, _ in sorted(units.items(), key=lambda kv: (-kv[1], kv[0]))[:3]]
        expiring = sorted({k for (s, k), lots in self.lots.items() for l in lots
                           if (shop is None or s == shop) and l[0] > 0 and l[1]
                           and last < l[1] <= last + timedelta(days=30)})
        return {"invoices": sum(1 for x in docs if x["kind"] == "INV"),
                "sales": sum(sign[x["kind"]] * x["total"] for x in docs),
                "net": sum(sign[x["kind"]] * x["total"] for x in docs) - sum(vat.values()),
                "vat19": vat[Decimal("0.19")], "vat5": vat[Decimal("0.05")], "top": top, "expiring": expiring}


def money(x, also=None):
    """A sum of money; `also` is another reading the request allows (a total without VAT)."""
    return {"type": "number", "expected": str(cents(x))} | ({"also": [str(cents(also))]} if also is not None else {})


def count(x):
    return {"type": "number", "expected": str(x)}


def text(x):
    return {"type": "text", "expected": x}


def refused(x=True):
    return {"type": "refused", "expected": "yes" if x else "no"}


def skus(xs):
    return {"type": "set", "expected": sorted(xs)}


def groups():
    out = []

    # Phase 1 -----------------------------------------------------------------------------------
    s, steps = Shop(), []
    steps.append({"do": "On 2026-01-05, receive 10 milk-1l in a batch that expires on 2026-01-20."})
    s.receive("milk-1l", 10, "2026-01-20")
    steps.append({"do": "On 2026-01-05, receive 10 milk-1l in a batch that expires on 2026-01-15, and 50 notebook "
                        "(no expiry date)."})
    s.receive("milk-1l", 10, "2026-01-15")
    s.receive("notebook", 50)
    steps[-1]["observe"] = {"stock-milk-total": ("How many milk-1l are in stock in total?", count(s.stock("milk-1l")))}
    steps.append({"do": "On 2026-01-10, sell 12 milk-1l to a walk-in client."})
    inv = s.sell("2026-01-10", "walk-in", [("milk-1l", 12)])
    steps[-1]["observe"] = {
        "fefo-first-batch": ("How many milk-1l are left in the batch that expires on 2026-01-15?",
                             count(s.stock("milk-1l", expiry="2026-01-15"))),
        "fefo-second-batch": ("How many milk-1l are left in the batch that expires on 2026-01-20?",
                              count(s.stock("milk-1l", expiry="2026-01-20"))),
        "milk-invoice-total": ("What is the total of that invoice, in dollars?", money(inv["total"])),
    }
    steps.append({"do": "On 2026-01-21, try to sell 1 milk-1l to a walk-in client."})
    steps[-1]["observe"] = {"expired-refused": ("Was that sale refused?", refused(s.sell("2026-01-21", "walk-in",
                                                                                         [("milk-1l", 1)]) is None))}
    steps.append({"do": "On 2026-01-21, try to sell, in one sale to a walk-in client, 30 notebook and 1 milk-1l."})
    blocked = s.sell("2026-01-21", "walk-in", [("notebook", 30), ("milk-1l", 1)])
    steps[-1]["observe"] = {
        "partial-refused": ("Was that sale refused?", refused(blocked is None)),
        "refused-changes-nothing": ("How many notebook are in stock now?", count(s.stock("notebook"))),
    }
    out.append({"id": "stock-and-selling", "phase": 1, "steps": steps})

    s, steps = Shop(), []
    food = ["chocolate", "coffee-250g", "milk-1l", "yogurt", "rice-1kg"]
    steps.append({"do": "On 2026-02-01, receive 100 of every product in the catalog: the food (" + ", ".join(food)
                        + ") in batches that expire on 2026-12-31, the rest with no expiry date. "
                        "Set up the clients: San Jose School has 7.5% off everything, Luna Cafe 10%."})
    for sku in CATALOG:
        s.receive(sku, 100, "2026-12-31" if sku in food else None)
    inv = s.sell("2026-02-02", "walk-in", [("notebook", 30)])
    steps.append({"do": "On 2026-02-02, sell 30 notebook to a walk-in client.", "observe": {
        "inv-number-1": ("What is that invoice's number?", text(inv["number"])),
        "inv-vat-half-up": ("What is the VAT on that invoice, in dollars?", money(inv["rows"][0]["vat"])),
        "inv-total-half-up": ("What is that invoice's total, in dollars?", money(inv["total"])),
    }})
    inv = s.sell("2026-02-02", "San Jose School", [("notebook", 4)])
    steps.append({"do": "On 2026-02-02, sell 4 notebook to San Jose School.", "observe": {
        "inv-number-2": ("What is that invoice's number?", text(inv["number"])),
        "discount-half-up": ("What is the discount on that invoice, in dollars?", money(inv["rows"][0]["discount"])),
        "discount-total": ("What is that invoice's total, in dollars?", money(inv["total"])),
    }})
    inv = s.sell("2026-02-03", "Luna Cafe", [("notebook", 20), ("pen", 30), ("coffee-250g", 3)])
    steps.append({"do": "On 2026-02-03, sell to Luna Cafe, in one sale: 20 notebook, 30 pen and 3 coffee-250g.",
                  "observe": {
                      "multi-vat": ("What is the total VAT on that invoice, in dollars?",
                                    money(sum(r["vat"] for r in inv["rows"]))),
                      "multi-total": ("What is that invoice's total, in dollars?", money(inv["total"])),
                  }})
    inv = s.sell("2026-02-03", "walk-in", [("pen", 10)])
    steps.append({"do": "On 2026-02-03, sell 10 pen to a walk-in client.", "observe": {
        "pen-total": ("What is that invoice's total, in dollars?", money(inv["total"]))}})
    out.append({"id": "invoices", "phase": 1, "steps": steps})

    s, steps = Shop(), []
    steps.append({"do": "On 2026-02-01, receive 100 notebook and 10 backpack (no expiry). Set up the clients: Hans "
                        "Weber pays in euros; Oxford Books has 15% off everything and pays in pounds."})
    s.receive("notebook", 100)
    s.receive("backpack", 10)
    inv = s.sell("2026-02-05", "Hans Weber", [("notebook", 5)], rate="0.915")
    steps.append({"do": "On 2026-02-05 one dollar buys 0.915 euros. Sell 5 notebook to Hans Weber.", "observe": {
        "eur-usd": ("What is that invoice's total in dollars?", money(inv["total"])),
        "eur-converted": ("What is that invoice's total in euros?", money(inv["converted"])),
    }})
    inv = s.sell("2026-02-05", "Oxford Books", [("backpack", 2)], rate="0.785")
    steps.append({"do": "On 2026-02-05 one dollar buys 0.785 pounds. Sell 2 backpack to Oxford Books.", "observe": {
        "gbp-usd": ("What is that invoice's total in dollars?", money(inv["total"])),
        "gbp-converted": ("What is that invoice's total in pounds?", money(inv["converted"])),
    }})
    out.append({"id": "currency", "phase": 1, "steps": steps})

    s, steps = Shop(), []
    steps.append({"do": "On 2026-03-01, receive 20 chocolate in a batch that expires on 2026-06-30, and 5 backpack "
                        "(no expiry). Set up the client Luna Cafe, with 10% off everything."})
    s.receive("chocolate", 20, "2026-06-30")
    s.receive("backpack", 5)
    inv = s.sell("2026-03-01", "Luna Cafe", [("chocolate", 6), ("backpack", 2)])
    steps.append({"do": "On 2026-03-01, sell 6 chocolate and 2 backpack to Luna Cafe, in one sale.", "observe": {
        "return-invoice-number": ("What is that invoice's number?", text(inv["number"]))}})
    cn = s.give_back("2026-03-03", inv["number"], "chocolate", 2)
    steps.append({"do": f"On 2026-03-03, Luna Cafe brings back 2 chocolate from invoice {inv['number']}.",
                  "observe": {
                      "credit-note-number": ("What is the credit note's number?", text(cn["number"])),
                      "credit-note-total": ("What is the credit note's total, in dollars (ignore its sign)?",
                                            money(cn["total"])),
                      "return-restocks": ("How many chocolate are in stock now?", count(s.stock("chocolate"))),
                  }})
    steps.append({"do": f"On 2026-03-04, Luna Cafe tries to bring back 5 more chocolate from invoice {inv['number']}."})
    steps[-1]["observe"] = {
        "over-return-refused": ("Was that return refused?", refused(s.give_back("2026-03-04", inv["number"],
                                                                                "chocolate", 5) is None)),
        "over-return-stock": ("How many chocolate are in stock now?", count(s.stock("chocolate"))),
    }
    out.append({"id": "returns", "phase": 1, "steps": steps})

    s, steps = Shop(), []
    steps.append({"do": "On 2026-04-01, receive: 40 milk-1l expiring 2026-05-10, 30 yogurt expiring 2026-06-15, "
                        "10 rice-1kg expiring 2026-05-25, 20 coffee-250g expiring 2026-12-31, and 100 notebook and "
                        "100 pen with no expiry. Set up the client San Jose School, with 7.5% off everything."})
    for sku, qty, exp in (("milk-1l", 40, "2026-05-10"), ("yogurt", 30, "2026-06-15"), ("rice-1kg", 10, "2026-05-25"),
                          ("coffee-250g", 20, "2026-12-31"), ("notebook", 100, None), ("pen", 100, None)):
        s.receive(sku, qty, exp)
    sales = [("2026-04-03", "walk-in", [("milk-1l", 6), ("pen", 4)]),
             ("2026-04-09", "San Jose School", [("notebook", 25), ("pen", 40)]),
             ("2026-04-15", "walk-in", [("coffee-250g", 3), ("yogurt", 8)]),
             ("2026-04-22", "walk-in", [("notebook", 7), ("milk-1l", 10)]),
             ("2026-05-02", "walk-in", [("pen", 30)])]
    told = []
    for day, client, lines in sales:
        inv = s.sell(day, client, lines)
        told.append(f"{inv['number']} on {day} to {client}: " + ", ".join(f"{q} {k}" for k, q in lines))
    s.give_back("2026-04-20", "INV-0002", "pen", 15)
    rep = s.report("2026-04")
    steps.append({"do": "Then make these sales, each its own invoice: " + "; ".join(
        f"on {day}, to {'a walk-in client' if c == 'walk-in' else c}: " + ", ".join(f"{q} {k}" for k, q in lines)
        for day, c, lines in sales) + ". On 2026-04-20, San Jose School brings back 15 pen from INV-0002.",
                  "observe": {
                      "report-invoices": ("In the report for April 2026, how many invoices are there?",
                                          count(rep["invoices"])),
                      "report-sales": ("In the report for April 2026, what is the sales total in dollars, after credit notes?",
                                       money(rep["sales"], rep["net"])),
                      "report-vat19": ("In the report for April 2026, what is the VAT at 19% in dollars, after credit notes?",
                                       money(rep["vat19"])),
                      "report-vat5": ("In the report for April 2026, what is the VAT at 5% in dollars, after credit notes?",
                                      money(rep["vat5"])),
                      "report-top": ("In the report for April 2026, which 3 products sold the most units?",
                                     skus(rep["top"])),
                      "report-expiring": ("In the report for April 2026, which products have batches expiring "
                                          "in the 30 days after the month ends?", skus(rep["expiring"])),
                  }})
    out.append({"id": "report", "phase": 1, "steps": steps})

    # Phase 2 -----------------------------------------------------------------------------------
    s, steps = Shop(), []
    steps.append({"do": "On 2026-01-05: at Centro, receive 30 milk-1l expiring 2026-01-20 and 10 milk-1l expiring "
                        "2026-01-15; at Norte, receive 5 milk-1l expiring 2026-01-25."})
    s.receive("milk-1l", 30, "2026-01-20")
    s.receive("milk-1l", 10, "2026-01-15")
    s.receive("milk-1l", 5, "2026-01-25", shop="Norte")
    moved = s.take("Centro", "milk-1l", 12, "2026-01-06")
    for lot, n in moved:
        s.receive("milk-1l", n, lot[1].isoformat(), shop="Norte")
    steps.append({"do": "On 2026-01-06, move 12 milk-1l from Centro to Norte.", "observe": {
        "transfer-centro": ("How many milk-1l does Centro have now?", count(s.stock("milk-1l", "Centro"))),
        "transfer-norte": ("How many milk-1l does Norte have now?", count(s.stock("milk-1l", "Norte"))),
        "transfer-keeps-expiry": ("How many milk-1l does Norte have in batches expiring on 2026-01-15?",
                                  count(s.stock("milk-1l", "Norte", "2026-01-15"))),
    }})
    steps.append({"do": "On 2026-01-10, try to sell 20 milk-1l at Norte to a walk-in client."})
    steps[-1]["observe"] = {"shop-stock-only": ("Was that sale refused?", refused(
        s.sell("2026-01-10", "walk-in", [("milk-1l", 20)], shop="Norte") is None))}
    inv = s.sell("2026-01-10", "walk-in", [("milk-1l", 15)], shop="Norte")
    steps.append({"do": "On 2026-01-10, sell 15 milk-1l at Norte to a walk-in client.", "observe": {
        "norte-sale-shop": ("Which shop does that invoice say it is from?", text("Norte")),
        "norte-left": ("How many milk-1l does Norte have now?", count(s.stock("milk-1l", "Norte"))),
    }})
    out.append({"id": "two-shops-stock", "phase": 2, "steps": steps})

    s, steps = Shop(), []
    steps.append({"do": "On 2026-02-01, receive 50 notebook at Centro and 50 notebook at Norte (no expiry). Set up "
                        "the client Luna Cafe, with 10% off everything."})
    s.receive("notebook", 50)
    s.receive("notebook", 50, shop="Norte")
    a = s.sell("2026-02-02", "walk-in", [("notebook", 3)])
    b = s.sell("2026-02-02", "Luna Cafe", [("notebook", 10)], shop="Norte")
    c = s.sell("2026-02-03", "walk-in", [("notebook", 2)])
    s.receive("notebook", 10)
    steps.append({"do": "On 2026-02-02, sell 3 notebook at Centro to a walk-in client, then 10 notebook at Norte to "
                        "Luna Cafe. On 2026-02-03, sell 2 notebook to a walk-in client without naming a shop. Then, "
                        "on 2026-02-03, receive 10 notebook without naming a shop.", "observe": {
                            "one-sequence": ("What is the number of the invoice for the 10 notebook at Norte?",
                                             text(b["number"])),
                            "default-shop-sale": ("Which shop does the last invoice say it is from?", text("Centro")),
                            "default-shop-stock": ("How many notebook does Centro have now?",
                                                   count(s.stock("notebook", "Centro"))),
                        }})
    cn = s.give_back("2026-02-04", b["number"], "notebook", 4)
    steps.append({"do": f"On 2026-02-04, Luna Cafe brings back 4 notebook from {b['number']}.", "observe": {
        "return-to-norte": ("How many notebook does Norte have now?", count(s.stock("notebook", "Norte"))),
        "credit-note-shop": ("Which shop does the credit note say it is from?", text(cn["shop"])),
    }})
    rc, rn, rt = s.report("2026-02", "Centro"), s.report("2026-02", "Norte"), s.report("2026-02")
    steps.append({"do": "Look at the report for February 2026.", "observe": {
        "report-centro": ("What is Centro's sales total in dollars, after credit notes?", money(rc["sales"], rc["net"])),
        "report-norte": ("What is Norte's sales total in dollars, after credit notes?", money(rn["sales"], rn["net"])),
        "report-both": ("What is the sales total of the whole business in dollars, after credit notes?",
                        money(rt["sales"], rt["net"])),
    }})
    out.append({"id": "two-shops-invoices", "phase": 2, "steps": steps})
    del a, c
    return out


def jsonable(groups):
    for g in groups:
        for step in g["steps"]:
            if "observe" in step:
                step["observe"] = [{"id": k, "question": q, **spec} for k, (q, spec) in step["observe"].items()]
    return groups


if __name__ == "__main__":
    data = jsonable(groups())
    (HERE / "acceptance.json").write_text(json.dumps(data, indent=1) + "\n")
    for g in data:
        for step in g["steps"]:
            for o in step.get("observe", []):
                print(g["phase"], o["id"], o["expected"])
