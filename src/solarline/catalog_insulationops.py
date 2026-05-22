"""
Insulation operations: Insulation resistance tests, partial discharge surveys and cable
ageing keep faults rare.
"""

from __future__ import annotations

from solarline import declarations

INSULATION_RESISTANCE_TEST = declarations.chain(
    "engineering",
    name="insulation_resistance_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:resistance_mohm",
        "int:minimum_mohm",
        "day:tested_on",
        "text:tester_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "resistance_mohm"),
    summary_fields=("site_id", "resistance_mohm", "minimum_mohm", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

PARTIAL_DISCHARGE_SURVEY = declarations.chain(
    "engineering",
    name="partial_discharge_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:discharge_pc",
        "int:discharge_limit_pc",
        "day:surveyed_on",
        "text:detector_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "discharge_pc"),
    summary_fields=("site_id", "discharge_pc", "discharge_limit_pc", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

CABLE_AGEING_REVIEW = declarations.chain(
    "engineering",
    name="cable_ageing_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:ageing_bp",
        "bp:ageing_limit_bp",
        "day:reviewed_on",
        "int:cable_years",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "ageing_bp"),
    summary_fields=("site_id", "ageing_bp", "ageing_limit_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

JOINT_REPLACEMENT_RECORD = declarations.chain(
    "ops",
    name="joint_replacement_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:joints_replaced",
        "int:joints_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "joints_replaced"),
    summary_fields=("site_id", "joints_replaced", "joints_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

SHEATH_INTEGRITY_CHECK = declarations.chain(
    "ops",
    name="sheath_integrity_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:sections_checked",
        "int:sections_failed",
        "day:checked_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "sections_checked"),
    summary_fields=("site_id", "sections_checked", "sections_failed", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

ENTITIES = (
    INSULATION_RESISTANCE_TEST,
    PARTIAL_DISCHARGE_SURVEY,
    CABLE_AGEING_REVIEW,
    JOINT_REPLACEMENT_RECORD,
    SHEATH_INTEGRITY_CHECK,
)
