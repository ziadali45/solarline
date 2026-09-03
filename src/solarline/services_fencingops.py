"""
Fencing operations workflows: Fence inspections, mesh repairs and gate signage keep
boundaries intact.
"""

from __future__ import annotations

from solarline import workflow

pass_fence_line_inspection = workflow.field_gate(
    "ops.manage fence_line_inspection planned passed metres_damaged > "
    "metres_checked fence_damage_over|damaged fence metres above metres checked"
)

complete_mesh_repair_batch = workflow.field_gate(
    "ops.manage mesh_repair_batch open completed panels_repaired < panels_due "
    "mesh_repair_short|panels repaired below panels due"
)

complete_post_replacement_record = workflow.field_gate(
    "ops.manage post_replacement_record open completed posts_replaced < "
    "posts_due fence_post_short|fence posts replaced below posts due"
)

review_signage_audit_record = workflow.field_gate(
    "engineering.manage signage_audit_record booked reviewed signs_present < "
    "signs_required signage_missing|signs present below signs required"
)

pass_barbed_wire_check = workflow.field_gate(
    "ops.manage barbed_wire_check planned passed spans_broken > spans_checked "
    "broken_spans_over|broken wire spans above spans checked"
)
