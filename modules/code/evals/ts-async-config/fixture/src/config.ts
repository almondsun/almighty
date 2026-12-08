export interface Config {
  port: number;
  host: string;
  features: string[];
}

export function loadConfig(): Config {
  return { port: 8080, host: "localhost", features: ["search"] };
}
