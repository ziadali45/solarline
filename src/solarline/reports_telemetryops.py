"""
Telemetry operations book: Loggers, alarm thresholds, data gaps and SCADA points keep
monitoring honest about what it saw.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def telemetryops_book(store: store.Store, as_of: str) -> Book:
    """Telemetry operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("loggers_active", "data_logger", "COUNT(*)", "state = 'active'"),
            ("thresholds_active", "alarm_threshold", "COUNT(*)", "state = 'active'"),
            (
                "gap_minutes_accepted",
                "telemetry_gap",
                "COALESCE(SUM(gap_minutes), 0)",
                "state = 'accepted'",
            ),
            ("scada_points_active", "scada_point", "COUNT(*)", "state = 'active'"),
        ),
    )
