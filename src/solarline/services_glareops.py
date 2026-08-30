"""
Glare operations workflows: Glint assessments, receptor checks and screening maintenance
keep reflections managed.
"""

from __future__ import annotations

from solarline import workflow

review_glint_assessment_record = workflow.field_gate(
    "engineering.manage glint_assessment_record booked reviewed "
    "receptors_affected > receptors_assessed glare_receptors_over|affected "
    "receptors above receptors assessed"
)

complete_screening_planting_round = workflow.field_gate(
    "ops.manage screening_planting_round scheduled completed plants_set < "
    "plants_due screening_planting_short|plants set below plants due"
)

complete_receptor_complaint_review = workflow.field_gate(
    "commercial.manage receptor_complaint_review open completed "
    "complaints_reviewed < complaints_due glare_complaint_short|complaints "
    "reviewed below complaints due"
)

verify_screening_fence_check = workflow.field_gate(
    "ops.manage screening_fence_check planned verified panels_damaged > "
    "panels_checked screening_panels_over|damaged panels above panels checked"
)

complete_aviation_glare_notice = workflow.field_gate(
    "commercial.manage aviation_glare_notice scheduled completed notices_sent < "
    "notices_required aviation_notice_short|notices sent below notices required"
)
