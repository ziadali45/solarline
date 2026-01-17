"""
Tracker operations book: Tracker stow tests, drive checks and backtracking reviews keep
rows following the sun.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def trackerops_book(store: store.Store, as_of: str) -> Book:
    """Tracker operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "stow_tests tracker_stow_test count passed",
        "drives_checked tracker_drive_check sum:drives_checked verified",
        "shading_saved_bp backtracking_review sum:shading_saved_bp accepted",
        "battery_swap_cost_cents tracker_battery_swap sum:cost_cents completed",
        "angle_audits tracker_angle_audit count passed",
    )
