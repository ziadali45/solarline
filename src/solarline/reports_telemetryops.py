"""Telemetry operations book: Loggers, alarm thresholds, data gaps and SCADA points keep
monitoring honest about what it saw."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def telemetryops_book(store: store.Store, as_of: str) -> Book:
    """Telemetry operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "loggers_active data_logger count active",
        "thresholds_active alarm_threshold count active",
        "gap_minutes_accepted telemetry_gap sum:gap_minutes accepted",
        "scada_points_active scada_point count active",
    )
