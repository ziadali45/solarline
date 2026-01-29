"""
Flood operations book: Drainage checks, bund inspections and flood plans keep water away
from kit.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def floodops_book(store: store.Store, as_of: str) -> Book:
    """Flood operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "channels_checked drainage_check sum:channels_checked verified",
        "bund_volume_l bund_inspection sum:bund_volume_l passed",
        "flood_plans flood_plan_review count accepted",
        "culvert_cost_cents culvert_clearance sum:cost_cents completed",
        "sensors_checked water_level_sensor_check sum:sensors_checked verified",
    )
