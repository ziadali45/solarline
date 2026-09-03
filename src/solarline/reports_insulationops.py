"""
Insulation operations book: Insulation resistance tests, partial discharge surveys and
cable ageing keep faults rare.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def insulationops_book(store: store.Store, as_of: str) -> Book:
    """Insulation operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "insulation_mohm insulation_resistance_test sum:resistance_mohm passed",
        "discharge_pc partial_discharge_survey sum:discharge_pc reviewed",
        "cable_ageing_bp cable_ageing_review sum:ageing_bp accepted",
        "joint_cost_cents joint_replacement_record sum:cost_cents completed",
        "sheath_sections_checked sheath_integrity_check sum:sections_checked passed",
    )
