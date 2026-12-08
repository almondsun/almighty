import type { User } from "./user.ts";

export function contactKey(user: User): string {
  return user.email.trim().toLowerCase();
}

export function dedupe(users: User[]): User[] {
  const seen = new Set<string>();
  return users.filter((u) => {
    const key = contactKey(u);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}
