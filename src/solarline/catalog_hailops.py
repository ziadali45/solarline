"""
Hail operations: Hail assessments, glass checks and protection reviews keep storm damage
priced.
"""

from __future__ import annotations

from solarline import declarations

HAIL_ASSESSMENT = declarations.chain(
    "engineering",
    name="hail_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:modules_checked",
        "int:modules_cracked",
        "day:assessed_on",
        "int:stone_mm",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "modules_checked"),
    summary_fields=("site_id", "modules_checked", "modules_cracked", "assessed_on"),
    unique_fields=("site_id", "assessed_on"),
)

GLASS_INTEGRITY_CHECK = declarations.chain(
    "ops",
    name="glass_integrity_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:panels_tested",
        "int:panels_failed",
        "day:checked_on",
        "text:method",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "panels_tested"),
    summary_fields=("site_id", "panels_tested", "panels_failed", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

HAIL_PROTECTION_REVIEW = declarations.chain(
    "engineering",
    name="hail_protection_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:cover_bp",
        "bp:cover_target_bp",
        "day:reviewed_on",
        "text:insurer_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "cover_bp"),
    summary_fields=("site_id", "cover_bp", "cover_target_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

CRACKED_MODULE_SWAP = declarations.chain(
    "ops",
    name="cracked_module_swap",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:modules_swapped",
        "int:modules_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "modules_swapped"),
    summary_fields=("site_id", "modules_swapped", "modules_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

HAIL_SENSOR_CHECK = declarations.chain(
    "engineering",
    name="hail_sensor_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:hail_sensors_checked",
        "int:hail_sensors_faulty",
        "day:checked_on",
        "bp:availability_bp",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "hail_sensors_checked"),
    summary_fields=("site_id", "hail_sensors_checked", "hail_sensors_faulty", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

ENTITIES = (
    HAIL_ASSESSMENT,
    GLASS_INTEGRITY_CHECK,
    HAIL_PROTECTION_REVIEW,
    CRACKED_MODULE_SWAP,
    HAIL_SENSOR_CHECK,
)
