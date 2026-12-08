import { loadConfig } from "./config.ts";

export function isEnabled(feature: string): boolean {
  return loadConfig().features.includes(feature);
}

export function enabledCount(): number {
  const { features } = loadConfig();
  return features.length;
}
