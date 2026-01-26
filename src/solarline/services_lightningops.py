"""
Lightning operations workflows: Strike counters, surge checks and air terminal audits
keep lightning risk managed.
"""

from __future__ import annotations

from solarline import workflow

review_strike_counter_reading = workflow.gate(
    "ops.manage",
    "strike_counter_reading",
    "recorded",
    "reviewed",
    lambda row: int(row["strikes"]) > int(row["strike_limit"]),
    "strikes_over_limit",
    "recorded strikes above the review limit",
)

verify_surge_device_check = workflow.gate(
    "engineering.manage",
    "surge_device_check",
    "planned",
    "verified",
    lambda row: int(row["devices_failed"]) > int(row["devices_checked"]),
    "failed_surge_over",
    "failed surge devices above devices checked",
)

pass_air_terminal_audit = workflow.gate(
    "engineering.manage",
    "air_terminal_audit",
    "scheduled",
    "passed",
    lambda row: int(row["terminals_damaged"]) > int(row["terminals_checked"]),
    "damaged_terminals_over",
    "damaged terminals above terminals checked",
)

complete_surge_replacement = workflow.gate(
    "ops.manage",
    "surge_replacement",
    "open",
    "completed",
    lambda row: int(row["devices_replaced"]) < int(row["devices_due"]),
    "surge_replacement_short",
    "surge devices replaced below those due",
)

accept_lightning_risk_review = workflow.gate(
    "engineering.manage",
    "lightning_risk_review",
    "draft",
    "accepted",
    lambda row: int(row["risk_bp"]) > int(row["risk_limit_bp"]),
    "lightning_risk_over",
    "lightning risk above the accepted limit",
)
