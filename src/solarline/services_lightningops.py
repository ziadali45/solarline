"""Lightning operations workflows: Strike counters, surge checks and air terminal audits
keep lightning risk managed."""

from __future__ import annotations

from solarline import workflow

review_strike_counter_reading = workflow.field_gate(
    "ops.manage strike_counter_reading recorded reviewed strikes > strike_limit "
    "strikes_over_limit|recorded strikes above the review limit"
)

verify_surge_device_check = workflow.field_gate(
    "engineering.manage surge_device_check planned verified devices_failed > "
    "devices_checked failed_surge_over|failed surge devices above devices "
    "checked"
)

pass_air_terminal_audit = workflow.field_gate(
    "engineering.manage air_terminal_audit scheduled passed terminals_damaged > "
    "terminals_checked damaged_terminals_over|damaged terminals above terminals "
    "checked"
)

complete_surge_replacement = workflow.field_gate(
    "ops.manage surge_replacement open completed devices_replaced < devices_due "
    "surge_replacement_short|surge devices replaced below those due"
)

accept_lightning_risk_review = workflow.field_gate(
    "engineering.manage lightning_risk_review draft accepted risk_bp > "
    "risk_limit_bp lightning_risk_over|lightning risk above the accepted limit"
)
