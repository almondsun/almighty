import type { User } from "./user.ts";

export function displayContact(user: User): string {
  const domain = user.email.split("@")[1];
  return `${user.name} <${user.email}> (${domain})`;
}
