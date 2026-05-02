"""
Cable operations book: Cable insulation tests, trench inspections and joint records keep
circuits proven.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def cableops_book(store: store.Store, as_of: str) -> Book:
    """Cable operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "insulation_tests insulation_test count passed",
        "trenches_verified trench_inspection count verified",
        "joints_made cable_joint_record sum:joints_made verified",
        "route_length_m cable_route_survey sum:length_m accepted",
        "cable_replacement_cost_cents cable_replacement sum:cost_cents completed",
    )
