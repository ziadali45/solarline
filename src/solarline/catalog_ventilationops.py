"""
Ventilation operations: Inverter room airflow, filter changes and temperature reviews
keep electronics cool.
"""

from __future__ import annotations

from solarline import declarations

ROOM_AIRFLOW_CHECK = declarations.site_chain(
    "engineering",
    "room_airflow_check",
    ("int:airflow_m3h", "int:minimum_m3h", "day:checked_on", "text:meter_ref"),
    ("planned", "verified", "closed"),
)

FILTER_CHANGE_RECORD = declarations.site_chain(
    "ops",
    "filter_change_record",
    ("int:filters_changed", "int:filters_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ROOM_TEMPERATURE_REVIEW = declarations.site_chain(
    "engineering",
    "room_temperature_review",
    ("int:temp_c", "int:temp_limit_c", "day:reviewed_on", "text:sensor_ref"),
    ("draft", "accepted", "filed"),
)

LOUVRE_INSPECTION_RECORD = declarations.site_chain(
    "ops",
    "louvre_inspection_record",
    ("int:louvres_checked", "int:louvres_blocked", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

HUMIDITY_CONTROL_CHECK = declarations.site_chain(
    "engineering",
    "humidity_control_check",
    ("bp:humidity_bp", "bp:humidity_limit_bp", "day:checked_on", "text:sensor_ref"),
    ("planned", "verified", "closed"),
)

ENTITIES = (
    ROOM_AIRFLOW_CHECK,
    FILTER_CHANGE_RECORD,
    ROOM_TEMPERATURE_REVIEW,
    LOUVRE_INSPECTION_RECORD,
    HUMIDITY_CONTROL_CHECK,
)
