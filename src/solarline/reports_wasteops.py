"""
Waste operations book: Panel recycling, packaging waste and hazardous consignments keep
disposal lawful.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def wasteops_book(store: store.Store, as_of: str) -> Book:
    """Waste operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "panels_recycled panel_recycling_batch sum:panels_recycled completed",
        "waste_kg_diverted packaging_waste_record sum:kg_diverted reviewed",
        "drums_shipped hazardous_consignment_record sum:drums_shipped completed",
        "spill_drill_actions spill_response_drill sum:actions_done completed",
        "transfer_notes_checked waste_transfer_audit sum:notes_checked reviewed",
    )
