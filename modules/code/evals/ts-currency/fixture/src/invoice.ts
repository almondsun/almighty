import type { Product } from "./product.ts";
import { formatPrice } from "./price.ts";

export function invoiceTotal(lines: { product: Product; qty: number }[]): string {
  const total = lines.reduce((sum, l) => sum + l.product.price * l.qty, 0);
  const currency = lines[0]?.product.currency ?? "EUR";
  return `Total: ${formatPrice(total)} ${currency}`;
}
