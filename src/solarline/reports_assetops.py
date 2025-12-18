"""
Asset operations book: Insurance valuations, spares audits, tool calibrations and
vehicle replacements keep the asset base proven.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def assetops_book(store: store.Store, as_of: str) -> Book:
    """Asset operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "insured_cents",
                "insurance_valuation",
                "COALESCE(SUM(insured_cents), 0)",
                "state = 'agreed'",
            ),
            (
                "spares_lines_counted",
                "spares_audit",
                "COALESCE(SUM(lines_counted), 0)",
                "state = 'closed'",
            ),
            ("tools_calibrated", "tool_calibration", "COUNT(*)", "state = 'calibrated'"),
            (
                "replacement_budget_cents",
                "vehicle_replacement",
                "COALESCE(SUM(budget_cents), 0)",
                "state = 'approved'",
            ),
        ),
    )
