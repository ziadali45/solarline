"""
Insulation operations: Insulation resistance tests, partial discharge surveys and cable
ageing keep faults rare.
"""

from __future__ import annotations

from solarline import declarations

INSULATION_RESISTANCE_TEST = declarations.site_chain(
    "engineering",
    "insulation_resistance_test",
    ("int:resistance_mohm", "int:minimum_mohm", "day:tested_on", "text:tester_ref"),
    ("scheduled", "passed", "closed"),
)

PARTIAL_DISCHARGE_SURVEY = declarations.site_chain(
    "engineering",
    "partial_discharge_survey",
    ("int:discharge_pc", "int:discharge_limit_pc", "day:surveyed_on", "text:detector_ref"),
    ("booked", "reviewed", "closed"),
)

CABLE_AGEING_REVIEW = declarations.site_chain(
    "engineering",
    "cable_ageing_review",
    ("bp:ageing_bp", "bp:ageing_limit_bp", "day:reviewed_on", "int:cable_years"),
    ("draft", "accepted", "filed"),
)

JOINT_REPLACEMENT_RECORD = declarations.site_chain(
    "ops",
    "joint_replacement_record",
    ("int:joints_replaced", "int:joints_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

SHEATH_INTEGRITY_CHECK = declarations.site_chain(
    "ops",
    "sheath_integrity_check",
    ("int:sections_checked", "int:sections_failed", "day:checked_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

ENTITIES = (
    INSULATION_RESISTANCE_TEST,
    PARTIAL_DISCHARGE_SURVEY,
    CABLE_AGEING_REVIEW,
    JOINT_REPLACEMENT_RECORD,
    SHEATH_INTEGRITY_CHECK,
)
