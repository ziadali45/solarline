"""
Training academy book: Competency is assessed, apprentices progress, certifications
renew and drills are practised before they are needed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def academy_book(store: store.Store, as_of: str) -> Book:
    """Training academy position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("competencies_passed", "competency_assessment", "COUNT(*)", "state = 'passed'"),
            (
                "apprenticeships_completed",
                "apprenticeship_record",
                "COUNT(*)",
                "state = 'completed'",
            ),
            ("certifications_renewed", "certification_renewal", "COUNT(*)", "state = 'renewed'"),
            ("drills_closed", "safety_drill", "COUNT(*)", "state = 'closed'"),
        ),
    )
