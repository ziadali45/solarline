"""
Decommissioning operations workflows: Disconnection, dismantling and land restoration
return retired arrays to clean ground.
"""

from __future__ import annotations

from solarline import workflow

confirm_array_disconnection_record = workflow.field_gate(
    "ops.manage array_disconnection_record planned confirmed strings_isolated < "
    "strings_connected strings_left_connected|strings isolated below strings "
    "connected"
)

complete_module_dismantling_batch = workflow.field_gate(
    "ops.manage module_dismantling_batch scheduled completed modules_dismantled "
    "< modules_scheduled dismantling_batch_short|modules dismantled below "
    "modules scheduled"
)

verify_inverter_decommissioning_record = workflow.field_gate(
    "engineering.manage inverter_decommissioning_record planned verified "
    "inverters_deenergised < inverters_registered "
    "inverters_still_energised|inverters de-energised below inverters registered"
)

extract_mounting_post_extraction = workflow.field_gate(
    "ops.manage mounting_post_extraction open extracted posts_extracted < "
    "posts_installed posts_left_in_ground|mounting posts extracted below posts "
    "installed"
)

recover_buried_cable_recovery = workflow.field_gate(
    "commercial.manage buried_cable_recovery open recovered "
    "cable_metres_recovered < cable_metres_buried buried_cable_left|cable metres "
    "recovered below cable metres buried"
)

accept_land_restoration_survey = workflow.field_gate(
    "engineering.manage land_restoration_survey draft accepted topsoil_cover_bp "
    "< restoration_target_bp topsoil_cover_short|topsoil cover below the "
    "restoration target"
)

close_site_handover_inspection = workflow.field_gate(
    "ops.manage site_handover_inspection open closed defects_closed < "
    "defects_raised handover_defects_open|handover defects closed below defects "
    "raised"
)

release_decommissioning_bond_release = workflow.field_gate(
    "finance.manage decommissioning_bond_release pending released "
    "bond_released_cents > bond_held_cents bond_release_over_held|bond released "
    "above bond held"
)

certify_asbestos_sheet_clearance = workflow.field_gate(
    "engineering.manage asbestos_sheet_clearance planned certified "
    "sheets_removed < sheets_identified asbestos_sheets_remaining|asbestos "
    "sheets removed below sheets identified"
)

approve_grid_disconnection_certificate = workflow.field_gate(
    "commercial.manage grid_disconnection_certificate pending approved "
    "feeders_disconnected < feeders_supplied feeders_still_supplied|feeders "
    "disconnected below feeders supplied"
)
