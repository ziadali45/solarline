"""
Recycling operations workflows: Module batches, material recovery and waste manifests
keep end-of-life kit accounted.
"""

from __future__ import annotations

from solarline import workflow

process_module_recycling_batch = workflow.field_gate(
    "ops.manage module_recycling_batch received processed modules_recycled > "
    "modules_received recycled_over_received|modules recycled above modules "
    "received"
)

verify_glass_recovery_yield = workflow.field_gate(
    "engineering.manage glass_recovery_yield recorded verified yield_bp < "
    "yield_floor_bp glass_yield_low|glass recovery yield below floor"
)

complete_aluminium_frame_recovery = workflow.field_gate(
    "ops.manage aluminium_frame_recovery scheduled completed frames_recovered > "
    "frames_stripped frames_over_stripped|frames recovered above frames stripped"
)

verify_hazardous_waste_manifest = workflow.field_gate(
    "ops.manage hazardous_waste_manifest draft verified drums_shipped > "
    "drums_manifested drums_over_manifest|drums shipped above drums manifested"
)

grade_panel_reuse_grading = workflow.field_gate(
    "engineering.manage panel_reuse_grading booked graded panels_passed > "
    "panels_graded passed_panels_over_graded|panels passed above panels graded"
)

accept_recycling_contractor_audit = workflow.field_gate(
    "commercial.manage recycling_contractor_audit scheduled accepted "
    "diversion_bp < diversion_target_bp diversion_below_target|waste diversion "
    "below contractor target"
)

consign_battery_recycling_shipment = workflow.field_gate(
    "ops.manage battery_recycling_shipment packed consigned cells_shipped > "
    "cells_stored cells_over_stored|cells shipped above cells stored"
)

review_silicon_recovery_trial = workflow.field_gate(
    "engineering.manage silicon_recovery_trial booked reviewed purity_bp < "
    "purity_floor_bp silicon_purity_low|recovered silicon purity below floor"
)

accept_end_of_life_provision = workflow.field_gate(
    "finance.manage end_of_life_provision draft accepted provision_cents < "
    "estimated_cents eol_provision_short|end-of-life provision below estimated "
    "cost"
)

complete_decommissioning_waste_plan = workflow.field_gate(
    "ops.manage decommissioning_waste_plan open completed tonnes_removed < "
    "tonnes_planned waste_removal_short|waste tonnes removed below plan"
)
