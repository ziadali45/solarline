"""
Electrical design review book: Designs are checked before they are built: reviews, cable
schedules, protection coordination and earthing.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def design_book(store: store.Store, as_of: str) -> Book:
    """Electrical design review position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    designs_approved = store.aggregate(
        "SELECT COUNT(*) AS v FROM electrical_design_review WHERE state = 'approved'"
    )
    cable_schedules_issued = store.aggregate(
        "SELECT COUNT(*) AS v FROM cable_schedule WHERE state = 'issued'"
    )
    coordination_studies_issued = store.aggregate(
        "SELECT COUNT(*) AS v FROM protection_coordination_study WHERE state = 'issued'"
    )
    earthing_designs_approved = store.aggregate(
        "SELECT COUNT(*) AS v FROM earthing_design WHERE state IN ('approved','built')"
    )
    return {
        "as_of": day,
        "designs_approved": designs_approved["v"] if designs_approved["v"] is not None else None,
        "cable_schedules_issued": cable_schedules_issued["v"]
        if cable_schedules_issued["v"] is not None
        else None,
        "coordination_studies_issued": coordination_studies_issued["v"]
        if coordination_studies_issued["v"] is not None
        else None,
        "earthing_designs_approved": earthing_designs_approved["v"]
        if earthing_designs_approved["v"] is not None
        else None,
    }
