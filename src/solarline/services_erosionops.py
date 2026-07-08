"""
Erosion operations workflows: Erosion surveys, gully repairs and ground cover checks
keep soil in place.
"""

from __future__ import annotations

from solarline import workflow

review_erosion_survey_record = workflow.field_gate(
    "engineering.manage erosion_survey_record booked reviewed gullies_found > "
    "gullies_allowed gullies_over_allowance|gullies found above allowance"
)

complete_gully_repair_batch = workflow.field_gate(
    "ops.manage gully_repair_batch open completed gullies_repaired < gullies_due "
    "gully_repair_short|gullies repaired below gullies due"
)

accept_ground_cover_assessment = workflow.field_gate(
    "engineering.manage ground_cover_assessment draft accepted cover_bp < "
    "cover_floor_bp ground_cover_below_floor|ground cover below assessment floor"
)

pass_sediment_fence_check = workflow.field_gate(
    "ops.manage sediment_fence_check planned passed metres_failed > "
    "metres_checked sediment_fence_failed_over|failed sediment metres above "
    "metres checked"
)

complete_topsoil_restoration_record = workflow.field_gate(
    "ops.manage topsoil_restoration_record scheduled completed hectares_restored "
    "< hectares_planned topsoil_restoration_short|hectares restored below "
    "hectares planned"
)
