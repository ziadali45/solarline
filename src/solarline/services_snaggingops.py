"""
Snagging operations workflows: Snag lists, defect closures and handover walks keep
completion honest.
"""

from __future__ import annotations

from solarline import workflow

accept_snag_list_record = workflow.field_gate(
    "engineering.manage snag_list_record draft accepted snags_open > snags_total "
    "open_snags_over_total|open snags above snags total"
)

complete_defect_closure_batch = workflow.field_gate(
    "ops.manage defect_closure_batch open completed defects_closed < defects_due "
    "defect_closure_short|defects closed below defects due"
)

complete_handover_walk_record = workflow.field_gate(
    "engineering.manage handover_walk_record scheduled completed areas_walked < "
    "areas_total handover_walk_short|areas walked below areas total"
)

accept_punch_item_review = workflow.field_gate(
    "engineering.manage punch_item_review draft accepted items_reviewed < "
    "items_total punch_review_short|punch items reviewed below items total"
)

verify_completion_certificate_check = workflow.field_gate(
    "commercial.manage completion_certificate_check open verified conditions_met "
    "< conditions_total completion_conditions_short|conditions met below "
    "conditions total"
)
