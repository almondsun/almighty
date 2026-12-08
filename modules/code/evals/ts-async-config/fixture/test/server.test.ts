import { test } from "node:test";
import assert from "node:assert/strict";
import { address } from "../src/server.ts";

test("address", async () => {
  assert.equal(await address(), "http://localhost:8080");
});
