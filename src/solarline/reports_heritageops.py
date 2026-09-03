"""
Heritage operations book: Archaeology watching briefs, listed structure checks and finds
records keep heritage protected.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def heritageops_book(store: store.Store, as_of: str) -> Book:
    """Heritage operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "watching_brief_days watching_brief_record sum:days_covered completed",
        "listed_structures_checked listed_structure_check sum:structures_checked verified",
        "finds_processed finds_processing_record sum:finds_processed completed",
        "heritage_features_surveyed heritage_condition_survey sum:features_surveyed reviewed",
        "exclusion_zones_checked exclusion_zone_audit sum:zones_checked reviewed",
    )
