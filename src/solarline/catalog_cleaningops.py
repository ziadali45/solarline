"""
Cleaning operations: Wash cycles, water use and soiling recovery keep cleaning worth its
cost.
"""

from __future__ import annotations

from solarline import declarations

WASH_CYCLE = declarations.chain(
    "ops",
    name="wash_cycle",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:rows_washed",
        "int:rows_planned",
        "day:washed_on",
        "int:water_litres",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "rows_washed"),
    summary_fields=("site_id", "rows_washed", "rows_planned", "washed_on"),
    unique_fields=("site_id", "washed_on"),
)

SOILING_RECOVERY_CHECK = declarations.chain(
    "engineering",
    name="soiling_recovery_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:recovery_bp",
        "bp:recovery_target_bp",
        "day:checked_on",
        "text:method",
    ),
    states=("booked", "verified", "closed"),
    readonly_fields=("site_id", "recovery_bp"),
    summary_fields=("site_id", "recovery_bp", "recovery_target_bp", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

CLEANING_WATER_ACCOUNT = declarations.chain(
    "finance",
    name="cleaning_water_account",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:litres_used",
        "int:litres_budget",
        "day:accounted_on",
        "cents:cost_cents",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "litres_used"),
    summary_fields=("site_id", "litres_used", "litres_budget", "accounted_on"),
    unique_fields=("site_id", "accounted_on"),
)

ROBOT_CLEANER_SERVICE = declarations.chain(
    "ops",
    name="robot_cleaner_service",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:robots_serviced",
        "int:robots_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "robots_serviced"),
    summary_fields=("site_id", "robots_serviced", "robots_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

CLEANING_CONTRACT_REVIEW = declarations.chain(
    "commercial",
    name="cleaning_contract_review",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "bp:saving_bp",
        "bp:saving_target_bp",
        "day:reviewed_on",
        "cents:value_cents",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("customer_id", "saving_bp"),
    summary_fields=("customer_id", "saving_bp", "saving_target_bp", "reviewed_on"),
    unique_fields=("customer_id", "reviewed_on"),
)

ENTITIES = (
    WASH_CYCLE,
    SOILING_RECOVERY_CHECK,
    CLEANING_WATER_ACCOUNT,
    ROBOT_CLEANER_SERVICE,
    CLEANING_CONTRACT_REVIEW,
)
