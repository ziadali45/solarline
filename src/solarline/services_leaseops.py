"""
Lease operations workflows: Lease obligations, boundary inspections and rent reviews
keep land rights clean.
"""

from __future__ import annotations

from solarline import workflow

accept_lease_obligation_review = workflow.field_gate(
    "commercial.manage lease_obligation_review draft accepted obligations_met < "
    "obligations_total lease_obligations_short|obligations met below obligations "
    "total"
)

verify_boundary_inspection_record = workflow.field_gate(
    "ops.manage boundary_inspection_record planned verified markers_missing > "
    "markers_checked boundary_markers_over|missing markers above markers checked"
)

settle_rent_review_record = workflow.field_gate(
    "finance.manage rent_review_record open settled rent_agreed_cents < "
    "rent_due_cents rent_review_short|rent agreed below rent due"
)

review_wayleave_audit_record = workflow.field_gate(
    "commercial.manage wayleave_audit_record booked reviewed agreements_expired "
    "> agreements_checked expired_wayleaves_over|expired agreements above "
    "agreements checked"
)

complete_land_restoration_check = workflow.field_gate(
    "engineering.manage land_restoration_check scheduled completed "
    "hectares_restored < hectares_due land_restoration_short|hectares restored "
    "below hectares due"
)
