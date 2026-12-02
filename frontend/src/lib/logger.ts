type LogMethod = "debug" | "info" | "warn" | "error";
const priorities: Record<LogMethod, number> = { debug: 10, info: 20, warn: 30, error: 40 };

function configuredThreshold(): number {
  const raw = process.env.NEXT_PUBLIC_LOG_LEVEL || "warning";
  const levels = raw.split(",").map((level) => level.trim().toLowerCase());
  const valid = levels.map((level) => priorities[level as LogMethod]).filter(Number.isFinite);
  return valid.length ? Math.min(...valid) : priorities.warn;
}

export const logger = Object.fromEntries(
  (Object.keys(priorities) as LogMethod[]).map((method) => [
    method,
    (...args: unknown[]) => {
      if (priorities[method] >= configuredThreshold()) console[method](...args);
    },
  ]),
) as Record<LogMethod, (...args: unknown[]) => void>;
