"""
Roofing and mounting substrate book: The roof carries the array for decades: condition,
load, penetrations and membrane are surveyed before rails land.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def roofing_book(store: store.Store, as_of: str) -> Book:
    """Roofing and mounting substrate position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("roof_surveys_issued", "roof_condition_survey", "COUNT(*)", "state = 'issued'"),
            (
                "roof_load_headroom_kg_m2",
                "roof_load_assessment",
                "COALESCE(MIN(capacity_kg_m2 - dead_load_kg_m2 - snow_load_kg_m2), 0)",
                "state = 'approved'",
            ),
            (
                "penetrations_sealed",
                "penetration_detail",
                "COALESCE(SUM(sealed_count), 0)",
                "state IN ('sealed','inspected')",
            ),
            ("membrane_inspections_closed", "membrane_inspection", "COUNT(*)", "state = 'closed'"),
        ),
    )
