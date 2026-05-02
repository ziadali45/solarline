"""
Thermal operations book: Thermal scans, cooling checks and heat derating keep hot spots
found early.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def thermalops_book(store: store.Store, as_of: str) -> Book:
    """Thermal operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "thermal_hotspots thermal_scan sum:hotspots reviewed",
        "cooling_checks cooling_check count verified",
        "derating_bp heat_derating_review sum:derating_bp accepted",
        "junction_boxes_checked junction_box_inspection sum:boxes_checked passed",
        "remediation_cost_cents thermal_remediation sum:cost_cents verified",
    )
