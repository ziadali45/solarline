"""
Lightning operations: Strike counters, surge checks and air terminal audits keep
lightning risk managed.
"""

from __future__ import annotations

from solarline import declarations

STRIKE_COUNTER_READING = declarations.chain(
    "ops",
    name="strike_counter_reading",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:strikes",
        "int:strike_limit",
        "day:read_on",
        "text:counter_ref",
    ),
    states=("recorded", "reviewed", "closed"),
    readonly_fields=("site_id", "strikes"),
    summary_fields=("site_id", "strikes", "strike_limit", "read_on"),
    unique_fields=("site_id", "read_on"),
)

SURGE_DEVICE_CHECK = declarations.chain(
    "engineering",
    name="surge_device_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:devices_checked",
        "int:devices_failed",
        "day:checked_on",
        "text:device_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "devices_checked"),
    summary_fields=("site_id", "devices_checked", "devices_failed", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

AIR_TERMINAL_AUDIT = declarations.chain(
    "engineering",
    name="air_terminal_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:terminals_checked",
        "int:terminals_damaged",
        "day:audited_on",
        "bp:coverage_bp",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "terminals_checked"),
    summary_fields=("site_id", "terminals_checked", "terminals_damaged", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

SURGE_REPLACEMENT = declarations.chain(
    "ops",
    name="surge_replacement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:devices_replaced",
        "int:devices_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "devices_replaced"),
    summary_fields=("site_id", "devices_replaced", "devices_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

LIGHTNING_RISK_REVIEW = declarations.chain(
    "engineering",
    name="lightning_risk_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:risk_bp",
        "bp:risk_limit_bp",
        "day:reviewed_on",
        "text:standard_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "risk_bp"),
    summary_fields=("site_id", "risk_bp", "risk_limit_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

ENTITIES = (
    STRIKE_COUNTER_READING,
    SURGE_DEVICE_CHECK,
    AIR_TERMINAL_AUDIT,
    SURGE_REPLACEMENT,
    LIGHTNING_RISK_REVIEW,
)
