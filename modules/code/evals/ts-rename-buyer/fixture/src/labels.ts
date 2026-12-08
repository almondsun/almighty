import type { Order } from "./order.ts";

export function shippingLabel(order: Order): string {
  const units = order.items.reduce((n, i) => n + i.qty, 0);
  return `${order.customerName.toUpperCase()} — order ${order.id} — ${units} unit(s)`;
}
