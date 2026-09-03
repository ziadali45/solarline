"""
Waste operations workflows: Panel recycling, packaging waste and hazardous consignments
keep disposal lawful.
"""

from __future__ import annotations

from solarline import workflow

complete_panel_recycling_batch = workflow.field_gate(
    "ops.manage panel_recycling_batch scheduled completed panels_recycled < "
    "panels_due panel_recycling_short|panels recycled below panels due"
)

review_packaging_waste_record = workflow.field_gate(
    "ops.manage packaging_waste_record booked reviewed kg_diverted > kg_total "
    "diverted_over_total|diverted waste above total waste"
)

complete_hazardous_consignment_record = workflow.field_gate(
    "ops.manage hazardous_consignment_record scheduled completed drums_shipped < "
    "drums_due consignment_short|drums shipped below drums due"
)

complete_spill_response_drill = workflow.field_gate(
    "engineering.manage spill_response_drill scheduled completed actions_done < "
    "actions_required spill_drill_short|drill actions done below actions "
    "required"
)

review_waste_transfer_audit = workflow.field_gate(
    "commercial.manage waste_transfer_audit booked reviewed notes_missing > "
    "notes_checked transfer_notes_over|missing notes above notes checked"
)
