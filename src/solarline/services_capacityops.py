"""Capacity operations workflows: Nameplate audits, export tests and capacity claims keep
declared megawatts honest."""

from __future__ import annotations

from solarline import workflow

verify_nameplate_capacity_audit = workflow.field_gate(
    "engineering.manage nameplate_capacity_audit booked verified declared_kw > "
    "nameplate_kw declared_over_nameplate|declared capacity above nameplate "
    "rating"
)

pass_export_capacity_test = workflow.field_gate(
    "engineering.manage export_capacity_test scheduled passed export_kw > "
    "connection_kw export_over_connection|exported capacity above connection "
    "limit"
)

accept_availability_capacity_claim = workflow.field_gate(
    "commercial.manage availability_capacity_claim draft accepted available_bp < "
    "contracted_bp availability_below_contract|available capacity below "
    "contracted level"
)

acknowledge_curtailment_capacity_notice = workflow.field_gate(
    "ops.manage curtailment_capacity_notice issued acknowledged curtailed_kw < "
    "instructed_kw curtailment_below_instruction|curtailed capacity below "
    "operator instruction"
)

complete_capacity_upgrade_plan = workflow.field_gate(
    "engineering.manage capacity_upgrade_plan open completed added_kw < "
    "planned_kw capacity_upgrade_short|added capacity below planned upgrade"
)

accept_inverter_loading_balance = workflow.field_gate(
    "engineering.manage inverter_loading_balance draft accepted dc_kw > "
    "dc_limit_kw dc_loading_over_limit|DC loading above inverter limit"
)

accept_capacity_factor_review = workflow.field_gate(
    "finance.manage capacity_factor_review draft accepted factor_bp < "
    "forecast_bp capacity_factor_below_forecast|capacity factor below forecast"
)

confirm_grid_capacity_reservation = workflow.field_gate(
    "commercial.manage grid_capacity_reservation requested confirmed reserved_kw "
    "> offered_kw reservation_over_offer|reserved grid capacity above offered "
    "capacity"
)

deliver_peak_capacity_dispatch = workflow.field_gate(
    "ops.manage peak_capacity_dispatch scheduled delivered dispatched_kw < "
    "committed_kw peak_dispatch_short|dispatched peak capacity below commitment"
)

review_capacity_shortfall_notice = workflow.field_gate(
    "ops.manage capacity_shortfall_notice issued reviewed shortfall_kw > "
    "tolerance_kw shortfall_over_tolerance|capacity shortfall above tolerance"
)
