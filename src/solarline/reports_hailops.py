"""
Hail operations book: Hail assessments, glass checks and protection reviews keep storm
damage priced.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def hailops_book(store: store.Store, as_of: str) -> Book:
    """Hail operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "modules_checked hail_assessment sum:modules_checked reviewed",
        "panels_tested glass_integrity_check sum:panels_tested verified",
        "hail_reviews hail_protection_review count accepted",
        "module_swap_cost_cents cracked_module_swap sum:cost_cents completed",
        "hail_hail_sensors_checked hail_sensor_check sum:hail_sensors_checked verified",
    )
