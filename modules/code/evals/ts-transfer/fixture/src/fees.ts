import type { Payment } from "./payment.ts";

export function fee(p: Payment): number {
  switch (p.method) {
    case "card":
      return Math.round((p.amount * 0.029 + 0.3) * 100) / 100;
    case "cash":
      return 0;
    default: {
      const unhandled: never = p;
      return unhandled;
    }
  }
}
