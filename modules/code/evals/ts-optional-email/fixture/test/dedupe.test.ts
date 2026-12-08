import { test } from "node:test";
import assert from "node:assert/strict";
import { dedupe } from "../src/dedupe.ts";

test("dedupe by email, case-insensitive", () => {
  const users = [
    { id: 1, name: "A", email: "a@x.com" },
    { id: 2, name: "A2", email: " A@X.com" },
  ];
  assert.deepEqual(dedupe(users).map((u) => u.id), [1]);
});
