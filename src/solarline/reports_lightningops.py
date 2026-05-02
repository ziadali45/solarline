"""
Lightning operations book: Strike counters, surge checks and air terminal audits keep
lightning risk managed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def lightningops_book(store: store.Store, as_of: str) -> Book:
    """Lightning operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "strikes strike_counter_reading sum:strikes reviewed",
        "surge_devices_checked surge_device_check sum:devices_checked verified",
        "terminals_checked air_terminal_audit sum:terminals_checked passed",
        "surge_replacement_cost_cents surge_replacement sum:cost_cents completed",
        "risk_reviews lightning_risk_review count accepted",
    )
