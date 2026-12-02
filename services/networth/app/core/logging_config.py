import logging
import os


def parse_log_level(value: str | None = None) -> int:
    """Resolve comma-separated levels to their most verbose threshold."""
    levels = (value or os.getenv("LOG_LEVEL", "warning")).split(",")
    numeric = [getattr(logging, part.strip().upper(), None) for part in levels]
    valid = [level for level in numeric if isinstance(level, int)]
    return min(valid) if valid else logging.WARNING


def configure_logging(value: str | None = None) -> int:
    level = parse_log_level(value)
    logging.basicConfig(level=level)
    logging.getLogger().setLevel(level)
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logging.getLogger(name).setLevel(level)
    return level
