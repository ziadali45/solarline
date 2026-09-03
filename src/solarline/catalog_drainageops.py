"""
Drainage operations: Drainage inspections, abstraction metering and flood checks keep
water managed.
"""

from __future__ import annotations

from solarline import declarations

DRAINAGE_INSPECTION_RECORD = declarations.site_chain(
    "engineering",
    "drainage_inspection_record",
    ("int:drains_checked", "int:drains_blocked", "day:inspected_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

ABSTRACTION_METER_READING = declarations.site_chain(
    "ops",
    "abstraction_meter_reading",
    ("int:kilolitres_used", "int:kilolitres_licensed", "day:read_on", "text:meter_ref"),
    ("booked", "reviewed", "closed"),
)

FLOOD_DEFENCE_CHECK = declarations.site_chain(
    "engineering",
    "flood_defence_check",
    ("int:defences_checked", "int:defences_failed", "day:checked_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

SILT_TRAP_SERVICE = declarations.site_chain(
    "ops",
    "silt_trap_service",
    ("int:traps_serviced", "int:traps_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

WATER_SAMPLING_ROUND = declarations.site_chain(
    "engineering",
    "water_sampling_round",
    ("int:samples_taken", "int:samples_due", "day:due_on", "text:lab_ref"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    DRAINAGE_INSPECTION_RECORD,
    ABSTRACTION_METER_READING,
    FLOOD_DEFENCE_CHECK,
    SILT_TRAP_SERVICE,
    WATER_SAMPLING_ROUND,
)
