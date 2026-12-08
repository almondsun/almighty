import { test } from "node:test";
import assert from "node:assert/strict";
import { formatPrice } from "../src/price.ts";
import { catalogLine } from "../src/catalog.ts";
import { cartSummary } from "../src/cart.ts";
import { invoiceTotal } from "../src/invoice.ts";

const fmt = formatPrice as unknown as (a: number, c: string) => string;
const mug = { sku: "A1", name: "Mug", price: 7.5, currency: "EUR" } as const;
const tee = { sku: "B2", name: "Tee", price: 20000, currency: "COP" } as const;

test("formatPrice takes the currency", () => {
  assert.equal(fmt(7.5, "EUR"), "€7.50");
  assert.equal(fmt(12, "USD"), "$12.00");
  assert.equal(fmt(20000, "COP"), "COP 20,000");
});
test("callers pass each product's currency", () => {
  assert.match(catalogLine(mug), /€7\.50$/);
  assert.deepEqual(cartSummary([{ product: tee, qty: 2 }]), ["2 x Tee = COP 40,000"]);
  assert.equal(invoiceTotal([{ product: mug, qty: 2 }]), "Total: €15.00");
});
