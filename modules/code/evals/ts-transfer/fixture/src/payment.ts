export type Payment =
  | { method: "card"; amount: number; last4: string }
  | { method: "cash"; amount: number };

export type Method = Payment["method"];
