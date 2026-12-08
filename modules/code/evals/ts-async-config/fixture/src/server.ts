import { loadConfig } from "./config.ts";

export function address(): string {
  const config = loadConfig();
  return `http://${config.host}:${config.port}`;
}
