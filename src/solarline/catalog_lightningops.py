"""
Lightning operations: Strike counters, surge checks and air terminal audits keep
lightning risk managed.
"""

from __future__ import annotations

from solarline import declarations

STRIKE_COUNTER_READING = declarations.site_chain(
    "ops",
    "strike_counter_reading",
    ("int:strikes", "int:strike_limit", "day:read_on", "text:counter_ref"),
    ("recorded", "reviewed", "closed"),
)

SURGE_DEVICE_CHECK = declarations.site_chain(
    "engineering",
    "surge_device_check",
    ("int:devices_checked", "int:devices_failed", "day:checked_on", "text:device_ref"),
    ("planned", "verified", "closed"),
)

AIR_TERMINAL_AUDIT = declarations.site_chain(
    "engineering",
    "air_terminal_audit",
    ("int:terminals_checked", "int:terminals_damaged", "day:audited_on", "bp:coverage_bp"),
    ("scheduled", "passed", "closed"),
)

SURGE_REPLACEMENT = declarations.site_chain(
    "ops",
    "surge_replacement",
    ("int:devices_replaced", "int:devices_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

LIGHTNING_RISK_REVIEW = declarations.site_chain(
    "engineering",
    "lightning_risk_review",
    ("bp:risk_bp", "bp:risk_limit_bp", "day:reviewed_on", "text:standard_ref"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    STRIKE_COUNTER_READING,
    SURGE_DEVICE_CHECK,
    AIR_TERMINAL_AUDIT,
    SURGE_REPLACEMENT,
    LIGHTNING_RISK_REVIEW,
)
