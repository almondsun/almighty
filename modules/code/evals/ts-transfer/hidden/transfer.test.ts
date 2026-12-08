import { test } from "node:test";
import assert from "node:assert/strict";
import { fee } from "../src/fees.ts";
import { receiptLine } from "../src/receipt.ts";
import { toCsv } from "../src/export.ts";
import { LABELS } from "../src/labels.ts";

const t = { method: "transfer", amount: 100, iban: "DE89370400440532013000" } as const;

test("transfer fee is a flat 0.50", () => {
  assert.equal(fee(t as never), 0.5);
});
test("receipt shows Bank transfer and the IBAN's last 4", () => {
  const line = receiptLine(t as never);
  assert.match(line, /Bank transfer/);
  assert.match(line, /3000/);
  assert.match(line, /100\.00/);
});
test("csv reference is the IBAN", () => {
  assert.match(toCsv([t as never]), /^transfer,100\.00,DE89370400440532013000$/m);
});
test("label", () => {
  assert.equal((LABELS as Record<string, string>).transfer, "Bank transfer");
});
test("card and cash unchanged", () => {
  assert.equal(fee({ method: "card", amount: 100, last4: "4242" }), 3.2);
  assert.match(receiptLine({ method: "card", amount: 10, last4: "4242" }), /^Card ending 4242: 10\.00/);
  assert.equal(fee({ method: "cash", amount: 5 }), 0);
});
