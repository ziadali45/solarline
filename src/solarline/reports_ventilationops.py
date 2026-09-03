"""
Ventilation operations book: Inverter room airflow, filter changes and temperature
reviews keep electronics cool.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def ventilationops_book(store: store.Store, as_of: str) -> Book:
    """Ventilation operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "room_airflow_m3h room_airflow_check sum:airflow_m3h verified",
        "filter_change_cost_cents filter_change_record sum:cost_cents completed",
        "room_temp_c room_temperature_review sum:temp_c accepted",
        "louvres_checked louvre_inspection_record sum:louvres_checked passed",
        "humidity_bp humidity_control_check sum:humidity_bp verified",
    )
