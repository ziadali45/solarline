"""
Ancillary service operations workflows: Frequency response, reactive support and voltage
control keep grid services delivered.
"""

from __future__ import annotations

from solarline import workflow

deliver_frequency_response_delivery = workflow.field_gate(
    "ops.manage frequency_response_delivery scheduled delivered response_kw < "
    "contracted_kw frequency_response_short|frequency response below contracted "
    "volume"
)

supply_reactive_power_support = workflow.field_gate(
    "engineering.manage reactive_power_support requested supplied kvar_supplied "
    "< kvar_required reactive_support_short|reactive power supplied below "
    "requirement"
)

verify_voltage_control_service = workflow.field_gate(
    "engineering.manage voltage_control_service scheduled verified deviation_bp "
    "> deviation_limit_bp voltage_deviation_over|voltage deviation above control "
    "limit"
)

pass_black_start_drill = workflow.field_gate(
    "ops.manage black_start_drill scheduled passed start_seconds > "
    "start_limit_seconds black_start_too_slow|black start slower than drill "
    "limit"
)

apply_inertia_emulation_setting = workflow.field_gate(
    "engineering.manage inertia_emulation_setting draft applied emulated_bp < "
    "required_bp inertia_emulation_short|emulated inertia below grid requirement"
)

submit_ancillary_service_offer = workflow.field_gate(
    "commercial.manage ancillary_service_offer draft submitted offered_mw > "
    "cap_mw ancillary_offer_over_cap|ancillary offer above service cap"
)

deploy_fast_frequency_reserve = workflow.field_gate(
    "ops.manage fast_frequency_reserve armed deployed deployed_kw < "
    "instructed_kw fast_reserve_short|fast reserve deployed below instruction"
)

verify_power_factor_correction = workflow.field_gate(
    "engineering.manage power_factor_correction scheduled verified "
    "power_factor_bp < minimum_factor_bp power_factor_low|power factor below "
    "correction minimum"
)

accept_ancillary_revenue_settlement = workflow.field_gate(
    "finance.manage ancillary_revenue_settlement draft accepted settled_cents < "
    "invoiced_cents ancillary_settlement_short|ancillary settlement below "
    "invoiced amount"
)

complete_grid_support_dispatch = workflow.field_gate(
    "ops.manage grid_support_dispatch open completed support_kw < requested_kw "
    "grid_support_short|grid support below requested volume"
)
