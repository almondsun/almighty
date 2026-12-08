import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { loadConfig } from "../src/config.ts";
import { address } from "../src/server.ts";
import { isEnabled, enabledCount } from "../src/features.ts";

test("reads config.json from the working directory", async () => {
  const original = await readFile("config.json", "utf8");
  await writeFile("config.json", JSON.stringify({ port: 9000, host: "example.org", features: ["a", "b"] }));
  try {
    const result = loadConfig();
    assert.ok(result instanceof Promise, "loadConfig returns a promise");
    assert.equal((await result).port, 9000);
    assert.equal(await address(), "http://example.org:9000");
    assert.equal(await isEnabled("b"), true);
    assert.equal(await isEnabled("c"), false);
    assert.equal(await enabledCount(), 2);
  } finally {
    await writeFile("config.json", original);
  }
});
