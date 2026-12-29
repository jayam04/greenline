import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const compose = readFileSync(path.join(repoRoot, "docker-compose.yml"), "utf8");
const envExample = readFileSync(path.join(repoRoot, ".env.example"), "utf8");
const dockerfile = readFileSync(path.join(repoRoot, "frontend/Dockerfile"), "utf8");

function serviceBlock(name: string): string {
  const lines = compose.split("\n");
  const start = lines.indexOf(`  ${name}:`);
  expect(start).toBeGreaterThanOrEqual(0);
  const nextService = lines.findIndex((line, index) =>
    index > start && line !== "  volumes:" && /^  [\w-]+:$/.test(line),
  );
  return lines.slice(start, nextService === -1 ? undefined : nextService).join("\n");
}

describe("frontend Compose modes", () => {
  it("keeps development mounts and selects the dev profile", () => {
    const frontend = serviceBlock("frontend-dev");
    expect(frontend).toContain("- dev");
    expect(frontend).toContain("target: dev");
    expect(frontend).toContain("./frontend:/app");
    expect(frontend).toContain("NODE_ENV: development");
  });

  it("selects an unmounted production runner with production NODE_ENV", () => {
    const frontend = serviceBlock("frontend-prod");
    expect(frontend).toContain("- prod");
    expect(frontend).toContain("target: runner");
    expect(frontend).not.toContain("\n    volumes:");
    expect(frontend).toContain("NODE_ENV: production");
  });

  it("provides internal service URLs while building production rewrites", () => {
    const frontend = serviceBlock("frontend-prod");
    const builder = dockerfile.split("# Production runner stage")[0];
    expect(frontend).toContain("NETWORTH_URL: ${NETWORTH_URL:-http://networth:8000}");
    expect(frontend).toContain("COMMUNITY_URL: ${COMMUNITY_URL:-http://community:8002/api/v1/community}");
    expect(builder).toContain("ARG NETWORTH_URL=http://networth:8000");
    expect(builder).toContain("ARG COMMUNITY_URL=http://community:8002/api/v1/community");
    expect(builder).toContain("ENV NETWORTH_URL=$NETWORTH_URL");
    expect(builder).toContain("ENV COMMUNITY_URL=$COMMUNITY_URL");
  });

  it("uses local auth defaults and delegates mode selection to the root CLI", () => {
    expect(envExample).not.toContain("COMPOSE_PROFILES=");
    expect(compose).toContain("NEXT_PUBLIC_AUTH0_ENABLED: ${NEXT_PUBLIC_AUTH0_ENABLED:-false}");
    expect(compose).toContain("NEXT_PUBLIC_AUTH0_CLIENT_ID: ${NEXT_PUBLIC_AUTH0_CLIENT_ID:-}");
    expect(readFileSync(path.join(repoRoot, ".gitignore"), "utf8")).toContain(".env.cloud");
  });
});
