"""
Switchgear operations book: Breaker tests, busbar inspections and mechanism servicing
keep switching safe.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def switchgearops_book(store: store.Store, as_of: str) -> Book:
    """Switchgear operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "breaker_open_ms breaker_timing_test sum:open_ms passed",
        "busbar_joints_checked busbar_inspection_record sum:joints_checked passed",
        "mechanism_cost_cents mechanism_service_visit sum:cost_cents completed",
        "sf6_pressure_mbar sf6_pressure_check sum:pressure_mbar verified",
        "cubicle_cost_cents switchgear_cleaning_record sum:cost_cents completed",
    )
