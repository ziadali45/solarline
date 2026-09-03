"""
Corrosion operations workflows: Coating checks, galvanising audits and rust treatment
keep steel sound.
"""

from __future__ import annotations

from solarline import workflow

verify_coating_thickness_check = workflow.field_gate(
    "engineering.manage coating_thickness_check planned verified thickness_um < "
    "minimum_um coating_too_thin|coating thickness below the minimum"
)

complete_rust_treatment_batch = workflow.field_gate(
    "ops.manage rust_treatment_batch open completed posts_treated < posts_due "
    "rust_treatment_short|posts treated below posts due"
)

pass_galvanising_audit = workflow.field_gate(
    "engineering.manage galvanising_audit booked passed samples_passed < "
    "samples_tested galvanising_samples_failed|galvanising samples passed below "
    "tested"
)

complete_anode_replacement_record = workflow.field_gate(
    "ops.manage anode_replacement_record open completed anodes_replaced < "
    "anodes_due anode_replacement_short|anodes replaced below anodes due"
)

accept_corrosion_rate_review = workflow.field_gate(
    "engineering.manage corrosion_rate_review draft accepted rate_um_year > "
    "rate_limit_um_year corrosion_rate_over|corrosion rate above the review "
    "limit"
)
