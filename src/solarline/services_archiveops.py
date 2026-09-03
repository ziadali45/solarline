"""
Archive operations workflows: Drawing registers, retention disposals and retrieval
audits keep records findable.
"""

from __future__ import annotations

from solarline import workflow

accept_drawing_register_review = workflow.field_gate(
    "engineering.manage drawing_register_review draft accepted drawings_stale > "
    "drawings_checked stale_drawings_over|stale drawings above drawings checked"
)

complete_retention_disposal_record = workflow.field_gate(
    "commercial.manage retention_disposal_record scheduled completed "
    "boxes_disposed < boxes_due retention_disposal_short|boxes disposed below "
    "boxes due"
)

complete_retrieval_audit_record = workflow.field_gate(
    "commercial.manage retrieval_audit_record open completed retrievals_done < "
    "retrievals_due retrieval_short|retrievals done below retrievals due"
)

verify_scan_quality_check = workflow.field_gate(
    "engineering.manage scan_quality_check planned verified pages_illegible > "
    "pages_checked illegible_pages_over|illegible pages above pages checked"
)

review_handover_pack_audit = workflow.field_gate(
    "engineering.manage handover_pack_audit booked reviewed sections_missing > "
    "sections_checked pack_sections_over|missing sections above sections checked"
)
