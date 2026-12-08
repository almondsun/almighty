export interface Product {
  sku: string;
  name: string;
  price: number;
  currency: "EUR" | "USD" | "COP";
}
