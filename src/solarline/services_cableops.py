"""
Cable operations workflows: Cable insulation tests, trench inspections and joint records
keep circuits proven.
"""

from __future__ import annotations

from solarline import workflow

pass_insulation_test = workflow.gate(
    "engineering.manage",
    "insulation_test",
    "booked",
    "passed",
    lambda row: int(row["resistance_mohm"]) < int(row["minimum_mohm"]),
    "insulation_below_minimum",
    "insulation resistance below the minimum",
)

verify_trench_inspection = workflow.gate(
    "ops.manage",
    "trench_inspection",
    "planned",
    "verified",
    lambda row: int(row["depth_mm"]) < int(row["minimum_depth_mm"]),
    "trench_too_shallow",
    "trench depth below the minimum",
)

verify_cable_joint_record = workflow.gate(
    "engineering.manage",
    "cable_joint_record",
    "recorded",
    "verified",
    lambda row: int(row["joints_tested"]) < int(row["joints_made"]),
    "joints_untested",
    "cable joints tested below joints made",
)

accept_cable_route_survey = workflow.gate(
    "engineering.manage",
    "cable_route_survey",
    "draft",
    "accepted",
    lambda row: int(row["length_m"]) > int(row["planned_length_m"]),
    "route_over_planned",
    "cable route longer than planned",
)

complete_cable_replacement = workflow.gate(
    "ops.manage",
    "cable_replacement",
    "open",
    "completed",
    lambda row: int(row["metres_replaced"]) < int(row["metres_required"]),
    "cable_replacement_short",
    "cable replaced below metres required",
)
