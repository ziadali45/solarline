"""
Lockout operations book: Lockout audits, tag checks and isolation verifications keep
work de-energised.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def lockoutops_book(store: store.Store, as_of: str) -> Book:
    """Lockout operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "locks_checked lockout_audit_record sum:locks_checked reviewed",
        "isolation_points_verified isolation_verification sum:points_verified accepted",
        "tag_stations_stocked tag_station_check sum:stations_stocked verified",
        "hasp_cost_cents hasp_replacement_batch sum:cost_cents completed",
        "energy_sources_checked stored_energy_review sum:sources_checked accepted",
    )
