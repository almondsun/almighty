import { test } from "node:test";
import assert from "node:assert/strict";
import { fromJson, toJson } from "../src/api.ts";

test("round trip", () => {
  const json = { id: "o1", customerName: "Ana", items: [{ sku: "A", qty: 1 }] };
  assert.deepEqual(toJson(fromJson(json)), json);
});
