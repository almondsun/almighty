import type { Product } from "./product.ts";
import { formatPrice } from "./price.ts";

export function cartSummary(items: { product: Product; qty: number }[]): string[] {
  return items.map(({ product, qty }) => `${qty} x ${product.name} = ${formatPrice(product.price * qty)}`);
}
