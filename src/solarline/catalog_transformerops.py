"""
Transformer operations: Oil analysis, cooling checks and tap changer servicing keep
transformers healthy.
"""

from __future__ import annotations

from solarline import declarations

OIL_ANALYSIS_RECORD = declarations.site_chain(
    "engineering",
    "oil_analysis_record",
    ("int:moisture_ppm", "int:moisture_limit_ppm", "day:sampled_on", "text:lab_ref"),
    ("booked", "reviewed", "closed"),
)

COOLING_FAN_CHECK = declarations.site_chain(
    "ops",
    "cooling_fan_check",
    ("int:fans_running", "int:fans_total", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

TAP_CHANGER_SERVICE = declarations.site_chain(
    "ops",
    "tap_changer_service",
    ("int:operations_done", "int:operations_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

WINDING_TEMPERATURE_REVIEW = declarations.site_chain(
    "engineering",
    "winding_temperature_review",
    ("int:temp_c", "int:temp_limit_c", "day:reviewed_on", "text:sensor_ref"),
    ("draft", "accepted", "filed"),
)

BUCHHOLZ_RELAY_TEST = declarations.site_chain(
    "engineering",
    "buchholz_relay_test",
    ("int:trips_tested", "int:trips_failed", "day:tested_on", "text:tester_ref"),
    ("scheduled", "passed", "closed"),
)

ENTITIES = (
    OIL_ANALYSIS_RECORD,
    COOLING_FAN_CHECK,
    TAP_CHANGER_SERVICE,
    WINDING_TEMPERATURE_REVIEW,
    BUCHHOLZ_RELAY_TEST,
)
