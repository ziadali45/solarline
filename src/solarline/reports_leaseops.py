"""
Lease operations book: Lease obligations, boundary inspections and rent reviews keep
land rights clean.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def leaseops_book(store: store.Store, as_of: str) -> Book:
    """Lease operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "lease_obligations_met lease_obligation_review sum:obligations_met accepted",
        "boundary_markers_checked boundary_inspection_record sum:markers_checked verified",
        "rent_agreed_total_cents rent_review_record sum:rent_agreed_cents settled",
        "wayleaves_checked wayleave_audit_record sum:agreements_checked reviewed",
        "hectares_restored land_restoration_check sum:hectares_restored completed",
    )
