"""
Hail operations: Hail assessments, glass checks and protection reviews keep storm damage
priced.
"""

from __future__ import annotations

from solarline import declarations

HAIL_ASSESSMENT = declarations.site_chain(
    "engineering",
    "hail_assessment",
    ("int:modules_checked", "int:modules_cracked", "day:assessed_on", "int:stone_mm"),
    ("booked", "reviewed", "closed"),
)

GLASS_INTEGRITY_CHECK = declarations.site_chain(
    "ops",
    "glass_integrity_check",
    ("int:panels_tested", "int:panels_failed", "day:checked_on", "text:method"),
    ("planned", "verified", "closed"),
)

HAIL_PROTECTION_REVIEW = declarations.site_chain(
    "engineering",
    "hail_protection_review",
    ("bp:cover_bp", "bp:cover_target_bp", "day:reviewed_on", "text:insurer_ref"),
    ("draft", "accepted", "filed"),
)

CRACKED_MODULE_SWAP = declarations.site_chain(
    "ops",
    "cracked_module_swap",
    ("int:modules_swapped", "int:modules_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

HAIL_SENSOR_CHECK = declarations.site_chain(
    "engineering",
    "hail_sensor_check",
    ("int:hail_sensors_checked", "int:hail_sensors_faulty", "day:checked_on", "bp:availability_bp"),
    ("planned", "verified", "closed"),
)

ENTITIES = (
    HAIL_ASSESSMENT,
    GLASS_INTEGRITY_CHECK,
    HAIL_PROTECTION_REVIEW,
    CRACKED_MODULE_SWAP,
    HAIL_SENSOR_CHECK,
)
