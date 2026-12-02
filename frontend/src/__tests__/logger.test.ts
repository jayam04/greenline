import { afterEach, describe, expect, it, vi } from "vitest";
import { logger } from "../lib/logger";

describe("frontend log level", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllEnvs();
  });

  it("treats debug,info as a threshold that enables debug and info", () => {
    vi.stubEnv("NEXT_PUBLIC_LOG_LEVEL", "debug,info");
    const debug = vi.spyOn(console, "debug").mockImplementation(() => {});
    const info = vi.spyOn(console, "info").mockImplementation(() => {});
    logger.debug("debug message");
    logger.info("info message");
    expect(debug).toHaveBeenCalledOnce();
    expect(info).toHaveBeenCalledOnce();
  });

  it("suppresses debug and info at warning threshold", () => {
    vi.stubEnv("NEXT_PUBLIC_LOG_LEVEL", "warning");
    const debug = vi.spyOn(console, "debug").mockImplementation(() => {});
    const info = vi.spyOn(console, "info").mockImplementation(() => {});
    logger.debug("debug message");
    logger.info("info message");
    expect(debug).not.toHaveBeenCalled();
    expect(info).not.toHaveBeenCalled();
  });
});
