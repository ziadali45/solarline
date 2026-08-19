"""
Drainage operations workflows: Drainage inspections, abstraction metering and flood
checks keep water managed.
"""

from __future__ import annotations

from solarline import workflow

verify_drainage_inspection_record = workflow.field_gate(
    "engineering.manage drainage_inspection_record planned verified "
    "drains_blocked > drains_checked blocked_drains_over|blocked drains above "
    "drains checked"
)

review_abstraction_meter_reading = workflow.field_gate(
    "ops.manage abstraction_meter_reading booked reviewed kilolitres_used > "
    "kilolitres_licensed abstraction_over_licence|kilolitres used above licensed "
    "volume"
)

pass_flood_defence_check = workflow.field_gate(
    "engineering.manage flood_defence_check planned passed defences_failed > "
    "defences_checked flood_defences_over|failed defences above defences checked"
)

complete_silt_trap_service = workflow.field_gate(
    "ops.manage silt_trap_service scheduled completed traps_serviced < traps_due "
    "silt_trap_short|traps serviced below traps due"
)

complete_water_sampling_round = workflow.field_gate(
    "engineering.manage water_sampling_round scheduled completed samples_taken < "
    "samples_due water_sample_short|samples taken below samples due"
)
