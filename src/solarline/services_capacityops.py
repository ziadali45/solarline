"""
Capacity operations workflows: Nameplate audits, export tests and capacity claims keep
declared megawatts honest.
"""

from __future__ import annotations

from solarline import workflow

verify_nameplate_capacity_audit = workflow.gate(
    "engineering.manage",
    "nameplate_capacity_audit",
    "booked",
    "verified",
    lambda row: int(row["declared_kw"]) > int(row["nameplate_kw"]),
    "declared_over_nameplate",
    "declared capacity above nameplate rating",
)

pass_export_capacity_test = workflow.gate(
    "engineering.manage",
    "export_capacity_test",
    "scheduled",
    "passed",
    lambda row: int(row["export_kw"]) > int(row["connection_kw"]),
    "export_over_connection",
    "exported capacity above connection limit",
)

accept_availability_capacity_claim = workflow.gate(
    "commercial.manage",
    "availability_capacity_claim",
    "draft",
    "accepted",
    lambda row: int(row["available_bp"]) < int(row["contracted_bp"]),
    "availability_below_contract",
    "available capacity below contracted level",
)

acknowledge_curtailment_capacity_notice = workflow.gate(
    "ops.manage",
    "curtailment_capacity_notice",
    "issued",
    "acknowledged",
    lambda row: int(row["curtailed_kw"]) < int(row["instructed_kw"]),
    "curtailment_below_instruction",
    "curtailed capacity below operator instruction",
)

complete_capacity_upgrade_plan = workflow.gate(
    "engineering.manage",
    "capacity_upgrade_plan",
    "open",
    "completed",
    lambda row: int(row["added_kw"]) < int(row["planned_kw"]),
    "capacity_upgrade_short",
    "added capacity below planned upgrade",
)

accept_inverter_loading_balance = workflow.gate(
    "engineering.manage",
    "inverter_loading_balance",
    "draft",
    "accepted",
    lambda row: int(row["dc_kw"]) > int(row["dc_limit_kw"]),
    "dc_loading_over_limit",
    "DC loading above inverter limit",
)

accept_capacity_factor_review = workflow.gate(
    "finance.manage",
    "capacity_factor_review",
    "draft",
    "accepted",
    lambda row: int(row["factor_bp"]) < int(row["forecast_bp"]),
    "capacity_factor_below_forecast",
    "capacity factor below forecast",
)

confirm_grid_capacity_reservation = workflow.gate(
    "commercial.manage",
    "grid_capacity_reservation",
    "requested",
    "confirmed",
    lambda row: int(row["reserved_kw"]) > int(row["offered_kw"]),
    "reservation_over_offer",
    "reserved grid capacity above offered capacity",
)

deliver_peak_capacity_dispatch = workflow.gate(
    "ops.manage",
    "peak_capacity_dispatch",
    "scheduled",
    "delivered",
    lambda row: int(row["dispatched_kw"]) < int(row["committed_kw"]),
    "peak_dispatch_short",
    "dispatched peak capacity below commitment",
)

review_capacity_shortfall_notice = workflow.gate(
    "ops.manage",
    "capacity_shortfall_notice",
    "issued",
    "reviewed",
    lambda row: int(row["shortfall_kw"]) > int(row["tolerance_kw"]),
    "shortfall_over_tolerance",
    "capacity shortfall above tolerance",
)
