import type { Payment } from "./payment.ts";

export function toCsv(payments: Payment[]): string {
  const rows = payments.map((p) =>
    [p.method, p.amount.toFixed(2), p.method === "card" ? p.last4 : ""].join(","),
  );
  return ["method,amount,reference", ...rows].join("\n");
}
