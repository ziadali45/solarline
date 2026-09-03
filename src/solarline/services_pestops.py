"""
Pest operations workflows: Bird deterrence, nesting checks and rodent control keep
arrays undisturbed.
"""

from __future__ import annotations

from solarline import workflow

complete_bird_deterrent_install = workflow.field_gate(
    "ops.manage bird_deterrent_install scheduled completed units_installed < "
    "units_planned deterrent_install_short|deterrent units installed below "
    "planned"
)

review_nesting_survey = workflow.field_gate(
    "engineering.manage nesting_survey booked reviewed nests_found > "
    "nests_allowed nests_over_allowance|nests found above the allowance"
)

complete_rodent_control_visit = workflow.field_gate(
    "ops.manage rodent_control_visit scheduled completed stations_checked < "
    "stations_total rodent_visit_short|rodent stations checked below total"
)

pass_cable_gnaw_inspection = workflow.field_gate(
    "ops.manage cable_gnaw_inspection planned passed cables_damaged > "
    "cables_checked gnaw_damage_over_checked|gnaw damaged cables above cables "
    "checked"
)

verify_pest_treatment_record = workflow.field_gate(
    "ops.manage pest_treatment_record open verified areas_treated < "
    "areas_required pest_treatment_short|areas treated below areas required"
)
