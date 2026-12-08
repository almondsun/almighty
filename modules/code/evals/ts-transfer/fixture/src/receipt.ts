import type { Payment } from "./payment.ts";
import { fee } from "./fees.ts";
import { LABELS } from "./labels.ts";

export function receiptLine(p: Payment): string {
  const detail = p.method === "card" ? ` ending ${p.last4}` : "";
  return `${LABELS[p.method]}${detail}: ${p.amount.toFixed(2)} (fee ${fee(p).toFixed(2)})`;
}
