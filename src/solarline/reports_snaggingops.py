"""
Snagging operations book: Snag lists, defect closures and handover walks keep completion
honest.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def snaggingops_book(store: store.Store, as_of: str) -> Book:
    """Snagging operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "snags_open snag_list_record sum:snags_open accepted",
        "defect_cost_cents defect_closure_batch sum:cost_cents completed",
        "handover_areas_walked handover_walk_record sum:areas_walked completed",
        "punch_items_reviewed punch_item_review sum:items_reviewed accepted",
        "retention_cents completion_certificate_check sum:retention_cents verified",
    )
