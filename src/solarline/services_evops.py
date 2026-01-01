"""
Charging operations workflows: Charger uptime, session disputes, roaming settlements and
load management keep charging revenue collectable.
"""

from __future__ import annotations

from solarline import workflow

review_charger_uptime = workflow.gate(
    "ops.manage",
    "charger_uptime_record",
    "recorded",
    "reviewed",
    lambda row: int(row["uptime_bp"]) < int(row["target_bp"]),
    "charger_uptime_below_target",
    "uptime below contracted target",
)

resolve_session_dispute = workflow.gate(
    "commercial.manage",
    "session_dispute",
    "open",
    "resolved",
    lambda row: int(row["correct_cents"]) > int(row["charged_cents"]),
    "dispute_correct_over_charged",
    "corrected amount exceeds amount charged",
)

agree_roaming_settlement = workflow.gate(
    "finance.manage",
    "roaming_settlement",
    "draft",
    "agreed",
    lambda row: int(row["net_cents"]) > int(row["gross_cents"]),
    "roaming_net_over_gross",
    "net settlement exceeds gross",
)

activate_load_management = workflow.gate(
    "ops.manage",
    "load_management_event",
    "planned",
    "active",
    lambda row: int(row["capped_kw"]) > int(row["limit_kw"]),
    "load_cap_over_limit",
    "cap exceeds site limit",
)
