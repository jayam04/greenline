import { describe, expect, it } from "vitest";
import fs from "fs";
import path from "path";
import { render, screen } from "@testing-library/react";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardTitle } from "@/components/ui/card";

const globalsCssPath = path.resolve(__dirname, "../app/globals.css");
const layoutPath = path.resolve(__dirname, "../app/layout.tsx");
const componentsJsonPath = path.resolve(__dirname, "../../components.json");
const css = fs.readFileSync(globalsCssPath, "utf-8");

const themeModes = [
  { theme: "indigo", mode: "light", selector: '[data-theme="indigo"]' },
  { theme: "indigo", mode: "dark", selector: 'html.dark[data-theme="indigo"]' },
  { theme: "lime", mode: "light", selector: '[data-theme="lime"]' },
  { theme: "lime", mode: "dark", selector: 'html.dark[data-theme="lime"]' },
  { theme: "paper", mode: "light", selector: '[data-theme="paper"]' },
  { theme: "paper", mode: "dark", selector: 'html.dark[data-theme="paper"]' },
  { theme: "graphite", mode: "light", selector: '[data-theme="graphite"]' },
  { theme: "graphite", mode: "dark", selector: 'html.dark[data-theme="graphite"]' },
  { theme: "amber", mode: "light", selector: '[data-theme="amber"]' },
  { theme: "amber", mode: "dark", selector: 'html.dark[data-theme="amber"]' },
];

function declarationsFor(selector: string): Record<string, string> {
  const selectorIndex = css.indexOf(selector);
  if (selectorIndex < 0) throw new Error(`Missing theme selector: ${selector}`);
  const openBrace = css.indexOf("{", selectorIndex);
  const closeBrace = css.indexOf("}", openBrace);
  return Object.fromEntries(
    [...css.slice(openBrace + 1, closeBrace).matchAll(/--([\w-]+):\s*([^;]+);/g)].map(
      ([, name, value]) => [name, value.trim()],
    ),
  );
}

function resolveOklch(name: string, declarations: Record<string, string>, seen = new Set<string>()) {
  if (seen.has(name)) throw new Error(`Circular token reference: ${name}`);
  const value = declarations[name];
  if (!value) throw new Error(`Missing token: --${name}`);
  const reference = value.match(/^var\(--([\w-]+)\)$/);
  if (reference) {
    seen.add(name);
    return resolveOklch(reference[1], declarations, seen);
  }
  const match = value.match(/oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)/);
  if (!match) throw new Error(`Unsupported color token --${name}: ${value}`);
  const lightness = Number(match[1]);
  const chroma = Number(match[2]);
  const hue = Number(match[3]);
  const radians = (hue * Math.PI) / 180;
  const a = chroma * Math.cos(radians);
  const b = chroma * Math.sin(radians);
  const l = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (lightness - 0.0894841775 * a - 1.291485548 * b) ** 3;
  const linear = [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
  ];
  return linear.map((channel) => {
    const srgb = channel <= 0.0031308
      ? 12.92 * channel
      : 1.055 * channel ** (1 / 2.4) - 0.055;
    return Math.min(1, Math.max(0, srgb));
  });
}

function luminance(rgb: number[]) {
  return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
}

function contrastRatio(foreground: number[], background: number[]) {
  const [lighter, darker] = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  return (lighter + 0.05) / (darker + 0.05);
}

describe("Shared design token contract", () => {
  it("keeps the shadcn base color configured as olive", () => {
    const json = JSON.parse(fs.readFileSync(componentsJsonPath, "utf-8"));
    expect(json.tailwind.baseColor).toBe("olive");
  });

  it.each(themeModes)("maps cards and popovers to the active surface in $theme $mode mode", ({ selector }) => {
    const declarations = declarationsFor(selector);
    expect(declarations.card).toBe("var(--surface)");
    expect(declarations.popover).toBe("var(--surface)");
  });

  it("keeps default-theme and compatibility card aliases semantic", () => {
    const cardAliases = [...css.matchAll(/--card:\s*([^;]+);/g)].map(([, value]) => value.trim());
    const popoverAliases = [...css.matchAll(/--popover:\s*([^;]+);/g)].map(([, value]) => value.trim());
    expect(cardAliases).toHaveLength(10);
    expect(popoverAliases).toHaveLength(10);
    expect(cardAliases.every((value) => value === "var(--surface)")).toBe(true);
    expect(popoverAliases.every((value) => value === "var(--surface)")).toBe(true);
  });

  it.each(themeModes)("provides accessible text and focus contrast in $theme $mode mode", ({ selector }) => {
    const declarations = declarationsFor(selector);
    const pairs: Array<[string, string, number]> = [
      ["foreground", "background", 4.5],
      ["muted", "background", 4.5],
      ["subtle", "background", 4.5],
      ["primary-foreground", "primary", 4.5],
      ["primary", "surface", 4.5],
      ["accent-foreground", "accent", 4.5],
      ["gain", "surface", 4.5],
      ["loss", "surface", 4.5],
      ["warn", "surface", 4.5],
      ["info", "surface", 4.5],
      ["ring", "surface", 3],
    ];

    for (const [foregroundName, backgroundName, minimum] of pairs) {
      const ratio = contrastRatio(
        resolveOklch(foregroundName, declarations),
        resolveOklch(backgroundName, declarations),
      );
      expect(ratio, `${foregroundName} on ${backgroundName}`).toBeGreaterThanOrEqual(minimum);
    }
  });

  it("keeps base text semantic and in sentence case", () => {
    const classes = buttonVariants({ variant: "default", size: "default" });
    expect(classes).toContain("rounded-control");
    expect(classes).toContain("text-label");
    expect(classes).toContain("tracking-normal");
    expect(classes).toContain("normal-case");
    expect(classes).not.toContain("rounded-none");
    expect(classes).not.toContain("tracking-widest");
    expect(classes).not.toContain("uppercase");
  });

  it("renders cards with semantic surface tokens and sentence-case titles", () => {
    render(
      <Card data-testid="design-card">
        <CardTitle>Account balance</CardTitle>
      </Card>,
    );
    expect(screen.getByTestId("design-card").className).toContain("rounded-card");
    expect(screen.getByTestId("design-card").className).toContain("border-border");
    expect(screen.getByTestId("design-card").className).toContain("shadow-card");
    expect(screen.getByText("Account balance").className).toContain("tracking-normal");
    expect(screen.getByText("Account balance").className).not.toContain("uppercase");
  });

  it("does not hardcode a body background in the root layout", () => {
    const layout = fs.readFileSync(layoutPath, "utf-8");
    expect(layout).not.toContain("bg-[#F3F4F6]");
    expect(layout).not.toContain("dark:bg-[#0B0F17]");
    expect(layout).toContain("bg-background");
    expect(layout).toContain("text-foreground");
  });
});
