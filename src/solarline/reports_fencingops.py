"""
Fencing operations book: Fence inspections, mesh repairs and gate signage keep
boundaries intact.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def fencingops_book(store: store.Store, as_of: str) -> Book:
    """Fencing operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "fence_metres_checked fence_line_inspection sum:metres_checked passed",
        "mesh_cost_cents mesh_repair_batch sum:cost_cents completed",
        "fence_post_cost_cents post_replacement_record sum:cost_cents completed",
        "signs_present signage_audit_record sum:signs_present reviewed",
        "wire_spans_checked barbed_wire_check sum:spans_checked passed",
    )
