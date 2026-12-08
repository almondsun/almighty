import { test } from "node:test";
import assert from "node:assert/strict";
import { fee } from "../src/fees.ts";

test("card fee", () => {
  assert.equal(fee({ method: "card", amount: 100, last4: "4242" }), 3.2);
});

test("cash has no fee", () => {
  assert.equal(fee({ method: "cash", amount: 100 }), 0);
});
