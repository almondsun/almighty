import type { Order } from "./order.ts";

// Wire format of the public API.
export type OrderJson = { id: string; customerName: string; items: { sku: string; qty: number }[] };

export function toJson(order: Order): OrderJson {
  return { id: order.id, customerName: order.customerName, items: order.items };
}

export function fromJson(json: OrderJson): Order {
  return { id: json.id, customerName: json.customerName, items: json.items };
}
