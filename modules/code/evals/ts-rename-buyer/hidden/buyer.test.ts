import { test } from "node:test";
import assert from "node:assert/strict";
import { fromJson, toJson } from "../src/api.ts";
import { shippingLabel } from "../src/labels.ts";
import { byCustomer, sortByCustomer } from "../src/search.ts";

const json = { id: "o1", customerName: "Ana", items: [{ sku: "A", qty: 2 }] };

test("Order uses buyerName, the API keeps customerName", () => {
  const order = fromJson(json) as unknown as Record<string, unknown>;
  assert.equal(order.buyerName, "Ana");
  assert.equal("customerName" in order, false);
  assert.deepEqual(toJson(order as never), json);
});
test("label, search and sort use the buyer", () => {
  const a = { id: "1", buyerName: "Zoe", items: [{ sku: "A", qty: 1 }] } as never;
  const b = { id: "2", buyerName: "ana", items: [] } as never;
  assert.equal(shippingLabel(a), "ZOE — order 1 — 1 unit(s)");
  assert.deepEqual(byCustomer([a, b], "AN").map((o: { id: string }) => o.id), ["2"]);
  assert.deepEqual(sortByCustomer([a, b]).map((o: { id: string }) => o.id), ["2", "1"]);
});
