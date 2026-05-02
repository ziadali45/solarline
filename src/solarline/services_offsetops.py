"""
Offset operations workflows: Carbon purchases, certificate retirements and origin
transfers keep claims backed.
"""

from __future__ import annotations

from solarline import workflow

confirm_carbon_offset_purchase = workflow.field_gate(
    "commercial.manage carbon_offset_purchase draft confirmed tonnes_bought < "
    "tonnes_pledged offset_purchase_short|offset tonnes bought below pledge"
)

retire_offset_retirement_certificate = workflow.field_gate(
    "commercial.manage offset_retirement_certificate issued retired "
    "certificates_retired < certificates_due "
    "offset_retirement_short|certificates retired below those due"
)

confirm_renewable_certificate_sale = workflow.field_gate(
    "finance.manage renewable_certificate_sale draft confirmed certificates_sold "
    "> certificates_held certificate_sale_over_held|certificates sold above "
    "certificates held"
)

verify_emissions_offset_audit = workflow.field_gate(
    "finance.manage emissions_offset_audit booked verified emissions_tonnes > "
    "offsets_tonnes emissions_over_offsets|emissions above offsets held"
)

confirm_guarantee_origin_transfer = workflow.field_gate(
    "commercial.manage guarantee_origin_transfer draft confirmed mwh_transferred "
    "> mwh_generated origin_transfer_over_generated|origin megawatt-hours "
    "transferred above generated"
)

accept_offset_project_diligence = workflow.field_gate(
    "commercial.manage offset_project_diligence draft accepted quality_bp < "
    "quality_floor_bp offset_quality_low|offset project quality below floor"
)

complete_biodiversity_offset_plan = workflow.field_gate(
    "engineering.manage biodiversity_offset_plan open completed "
    "hectares_restored < hectares_required biodiversity_offset_short|hectares "
    "restored below offset requirement"
)

issue_carbon_credit_issuance = workflow.field_gate(
    "finance.manage carbon_credit_issuance draft issued credits_issued > "
    "credits_verified credits_over_verified|credits issued above credits "
    "verified"
)

review_offset_shortfall_notice = workflow.field_gate(
    "commercial.manage offset_shortfall_notice issued reviewed shortfall_tonnes "
    "> grace_tonnes offset_shortfall_over_grace|offset shortfall above grace "
    "allowance"
)

accept_net_zero_ledger_entry = workflow.field_gate(
    "finance.manage net_zero_ledger_entry draft accepted net_tonnes > "
    "net_cap_tonnes net_tonnes_over_cap|net tonnes above ledger cap"
)
