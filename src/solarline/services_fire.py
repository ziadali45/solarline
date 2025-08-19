"""
Fire safety workflows: DC arcs and hot batteries are the fire load: assessments,
isolators, runaway plans and fire breaks stay current.
"""

from __future__ import annotations

from solarline import workflow

issue_fire_assessment = workflow.gate(
    "engineering.manage",
    "fire_risk_assessment",
    "draft",
    "issued",
    lambda row: row["risk"] == "high" and int(row["open_actions"]) > 0,
    "fire_actions_open",
    "high risk issued with open actions",
)

pass_dc_isolator = workflow.gate(
    "ops.manage",
    "dc_isolator_inspection",
    "inspected",
    "passed",
    lambda row: int(row["contact_resistance_milliohm"]) > int(row["limit_milliohm"]),
    "isolator_resistance_high",
    "contact resistance over stated limit",
)

approve_runaway_plan = workflow.gate(
    "engineering.manage",
    "thermal_runaway_plan",
    "draft",
    "approved",
    lambda row: int(row["separation_m"]) < int(row["required_separation_m"]),
    "runaway_separation_short",
    "separation below required distance",
)

close_fire_break = workflow.gate(
    "ops.manage",
    "fire_break_inspection",
    "inspected",
    "closed",
    lambda row: (
        int(row["width_m"]) < int(row["required_width_m"]) or int(row["obstruction_count"]) > 0
    ),
    "fire_break_blocked",
    "fire break narrow or obstructed",
)
