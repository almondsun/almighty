export interface Order {
  id: string;
  customerName: string;
  items: { sku: string; qty: number }[];
}
