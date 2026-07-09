"""
Erosion operations book: Erosion surveys, gully repairs and ground cover checks keep
soil in place.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def erosionops_book(store: store.Store, as_of: str) -> Book:
    """Erosion operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "gullies_found erosion_survey_record sum:gullies_found reviewed",
        "gully_cost_cents gully_repair_batch sum:cost_cents completed",
        "erosion_cover_bp ground_cover_assessment sum:cover_bp accepted",
        "sediment_metres_checked sediment_fence_check sum:metres_checked passed",
        "topsoil_cost_cents topsoil_restoration_record sum:cost_cents completed",
    )
