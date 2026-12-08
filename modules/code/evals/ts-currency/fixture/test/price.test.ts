import { test } from "node:test";
import assert from "node:assert/strict";
import { catalogLine } from "../src/catalog.ts";

test("catalog line has the price", () => {
  assert.match(catalogLine({ sku: "A1", name: "Mug", price: 7.5, currency: "EUR" }), /7\.50/);
});
