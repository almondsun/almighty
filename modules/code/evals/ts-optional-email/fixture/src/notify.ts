import type { User } from "./user.ts";

export type Message = { channel: "email" | "sms"; to: string; text: string };

export function welcome(user: User): Message {
  return { channel: "email", to: user.email, text: `Welcome, ${user.name}!` };
}
