import type { Order } from "./order.ts";

export function byCustomer(orders: Order[], query: string): Order[] {
  const q = query.toLowerCase();
  return orders.filter((o) => o.customerName.toLowerCase().includes(q));
}

export function sortByCustomer(orders: Order[]): Order[] {
  return [...orders].sort((a, b) => a["customerName"].localeCompare(b["customerName"]));
}
