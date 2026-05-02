"""Cable operations workflows: Cable insulation tests, trench inspections and joint records
keep circuits proven."""

from __future__ import annotations

from solarline import workflow

pass_insulation_test = workflow.field_gate(
    "engineering.manage insulation_test booked passed resistance_mohm < "
    "minimum_mohm insulation_below_minimum|insulation resistance below the "
    "minimum"
)

verify_trench_inspection = workflow.field_gate(
    "ops.manage trench_inspection planned verified depth_mm < minimum_depth_mm "
    "trench_too_shallow|trench depth below the minimum"
)

verify_cable_joint_record = workflow.field_gate(
    "engineering.manage cable_joint_record recorded verified joints_tested < "
    "joints_made joints_untested|cable joints tested below joints made"
)

accept_cable_route_survey = workflow.field_gate(
    "engineering.manage cable_route_survey draft accepted length_m > "
    "planned_length_m route_over_planned|cable route longer than planned"
)

complete_cable_replacement = workflow.field_gate(
    "ops.manage cable_replacement open completed metres_replaced < "
    "metres_required cable_replacement_short|cable replaced below metres "
    "required"
)
