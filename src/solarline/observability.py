"""Structured logging, optional error tracking and health probes."""

from __future__ import annotations

import contextlib
import os
import sys
from typing import Any

import structlog

from solarline import __version__, schema
from solarline.store import Store

log = structlog.get_logger("solarline")
_configured = False


def configure() -> None:
    """Configure logging once; Sentry only when a DSN is supplied."""
    global _configured
    if _configured:
        return
    _configured = True
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
    )
    dsn = os.environ.get("SOLARLINE_SENTRY_DSN")
    if dsn:
        import sentry_sdk

        sentry_sdk.init(dsn=dsn, release=f"solarline@{__version__}")


def health(store: Store) -> dict[str, Any]:
    """Health answer that survives a broken log sink."""
    version = schema.schema_version(store)
    result: dict[str, Any] = {
        "status": "ok" if version == schema.latest_version() else "degraded",
        "version": __version__,
        "schema_version": version,
        "latest_schema_version": schema.latest_version(),
    }
    with contextlib.suppress(OSError, ValueError):
        log.info("health", **result)
    return result
