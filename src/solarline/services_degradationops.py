"""
Degradation operations workflows: Degradation rate reviews, light induced loss checks
and warranty claims keep output priced.
"""

from __future__ import annotations

from solarline import workflow

accept_degradation_rate_review = workflow.field_gate(
    "engineering.manage degradation_rate_review draft accepted rate_bp > "
    "rate_limit_bp degradation_over_limit|degradation rate above review limit"
)

verify_light_induced_loss_check = workflow.field_gate(
    "engineering.manage light_induced_loss_check planned verified loss_bp > "
    "loss_limit_bp lid_loss_over|light induced loss above check limit"
)

accept_potential_induced_review = workflow.field_gate(
    "engineering.manage potential_induced_review draft accepted pid_bp > "
    "pid_limit_bp pid_over_limit|potential induced degradation above limit"
)

settle_output_warranty_claim = workflow.field_gate(
    "commercial.manage output_warranty_claim open settled claim_kwh > "
    "shortfall_kwh claim_over_shortfall|claimed energy above measured shortfall"
)

complete_module_ageing_sample = workflow.field_gate(
    "engineering.manage module_ageing_sample open completed samples_failed > "
    "samples_tested ageing_samples_failed_over|failed ageing samples above "
    "samples tested"
)
