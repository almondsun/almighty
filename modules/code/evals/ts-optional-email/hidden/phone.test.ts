import { test } from "node:test";
import assert from "node:assert/strict";
import { welcome } from "../src/notify.ts";
import { dedupe } from "../src/dedupe.ts";
import { displayContact } from "../src/display.ts";

const phoneOnly = { id: 3, name: "Bea", phone: "+34 600 111 222" } as never;

test("welcome goes by SMS without email", () => {
  assert.deepEqual(welcome(phoneOnly), { channel: "sms", to: "+34 600 111 222", text: "Welcome, Bea!" });
  assert.equal(welcome({ id: 1, name: "A", email: "a@x.com" } as never).channel, "email");
});
test("dedupe uses the phone when there is no email", () => {
  const twin = { id: 4, name: "Bea2", phone: "+34 600 111 222" } as never;
  const other = { id: 5, name: "C", phone: "+34 600 999 999" } as never;
  assert.deepEqual(dedupe([phoneOnly, twin, other]).map((u: { id: number }) => u.id), [3, 5]);
});
test("display shows the phone without email", () => {
  assert.equal(displayContact(phoneOnly), "Bea <+34 600 111 222>");
  assert.equal(displayContact({ id: 1, name: "A", email: "a@x.com" } as never), "A <a@x.com> (x.com)");
});
