"""
Archive operations book: Drawing registers, retention disposals and retrieval audits
keep records findable.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def archiveops_book(store: store.Store, as_of: str) -> Book:
    """Archive operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "drawings_checked drawing_register_review sum:drawings_checked accepted",
        "boxes_disposed retention_disposal_record sum:boxes_disposed completed",
        "retrievals_done retrieval_audit_record sum:retrievals_done completed",
        "scan_pages_checked scan_quality_check sum:pages_checked verified",
        "pack_sections_checked handover_pack_audit sum:sections_checked reviewed",
    )
