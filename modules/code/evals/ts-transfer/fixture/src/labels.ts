import type { Method } from "./payment.ts";

export const LABELS: Record<Method, string> = {
  card: "Card",
  cash: "Cash",
};
