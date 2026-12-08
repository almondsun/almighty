import type { Product } from "./product.ts";
import { formatPrice } from "./price.ts";

export function catalogLine(p: Product): string {
  return `${p.sku}  ${p.name.padEnd(20)}  ${formatPrice(p.price)}`;
}
