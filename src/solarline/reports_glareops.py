"""
Glare operations book: Glint assessments, receptor checks and screening maintenance keep
reflections managed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def glareops_book(store: store.Store, as_of: str) -> Book:
    """Glare operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "glare_receptors_assessed glint_assessment_record sum:receptors_assessed reviewed",
        "screening_plants_set screening_planting_round sum:plants_set completed",
        "glare_complaints_reviewed receptor_complaint_review sum:complaints_reviewed completed",
        "screening_panels_checked screening_fence_check sum:panels_checked verified",
        "aviation_notices_sent aviation_glare_notice sum:notices_sent completed",
    )
