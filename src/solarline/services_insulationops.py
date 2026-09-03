"""
Insulation operations workflows: Insulation resistance tests, partial discharge surveys
and cable ageing keep faults rare.
"""

from __future__ import annotations

from solarline import workflow

pass_insulation_resistance_test = workflow.field_gate(
    "engineering.manage insulation_resistance_test scheduled passed "
    "resistance_mohm < minimum_mohm insulation_below_minimum|insulation "
    "resistance below the minimum"
)

review_partial_discharge_survey = workflow.field_gate(
    "engineering.manage partial_discharge_survey booked reviewed discharge_pc > "
    "discharge_limit_pc discharge_over_limit|partial discharge above the survey "
    "limit"
)

accept_cable_ageing_review = workflow.field_gate(
    "engineering.manage cable_ageing_review draft accepted ageing_bp > "
    "ageing_limit_bp cable_ageing_over|cable ageing above the review limit"
)

complete_joint_replacement_record = workflow.field_gate(
    "ops.manage joint_replacement_record open completed joints_replaced < "
    "joints_due joint_replacement_short|joints replaced below joints due"
)

pass_sheath_integrity_check = workflow.field_gate(
    "ops.manage sheath_integrity_check planned passed sections_failed > "
    "sections_checked sheath_failures_over|failed sheath sections above sections "
    "checked"
)
