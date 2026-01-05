"""Training academy book: Competency is assessed, apprentices progress, certifications
renew and drills are practised before they are needed."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def academy_book(store: store.Store, as_of: str) -> Book:
    """Training academy position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "competencies_passed competency_assessment count passed",
        "apprenticeships_completed apprenticeship_record count completed",
        "certifications_renewed certification_renewal count renewed",
        "drills_closed safety_drill count closed",
    )
