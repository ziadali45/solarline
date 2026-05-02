"""Asset operations book: Insurance valuations, spares audits, tool calibrations and
vehicle replacements keep the asset base proven."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def assetops_book(store: store.Store, as_of: str) -> Book:
    """Asset operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "insured_cents insurance_valuation sum:insured_cents agreed",
        "spares_lines_counted spares_audit sum:lines_counted closed",
        "tools_calibrated tool_calibration count calibrated",
        "replacement_budget_cents vehicle_replacement sum:budget_cents approved",
    )
