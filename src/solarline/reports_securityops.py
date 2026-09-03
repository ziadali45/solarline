"""
Site security operations book: CCTV checks, alarm tests and patrol rounds keep sites
watched.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def securityops_book(store: store.Store, as_of: str) -> Book:
    """Site security operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "cameras_working cctv_camera_check sum:cameras_working verified",
        "alarm_zones_tested intruder_alarm_test sum:zones_tested passed",
        "patrol_cost_cents patrol_round_record sum:cost_cents completed",
        "gate_cost_cents gate_motor_service sum:cost_cents completed",
        "security_lights_working security_lighting_audit sum:lights_working reviewed",
    )
