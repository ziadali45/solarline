"""
Switchgear operations workflows: Breaker tests, busbar inspections and mechanism
servicing keep switching safe.
"""

from __future__ import annotations

from solarline import workflow

pass_breaker_timing_test = workflow.field_gate(
    "engineering.manage breaker_timing_test scheduled passed open_ms > "
    "open_limit_ms breaker_too_slow|breaker opening above timing limit"
)

pass_busbar_inspection_record = workflow.field_gate(
    "ops.manage busbar_inspection_record planned passed joints_hot > "
    "joints_checked hot_joints_over|hot busbar joints above joints checked"
)

complete_mechanism_service_visit = workflow.field_gate(
    "ops.manage mechanism_service_visit scheduled completed mechanisms_serviced "
    "< mechanisms_due mechanism_service_short|mechanisms serviced below "
    "mechanisms due"
)

verify_sf6_pressure_check = workflow.field_gate(
    "engineering.manage sf6_pressure_check planned verified pressure_mbar < "
    "minimum_mbar sf6_pressure_low|sf6 pressure below the minimum"
)

complete_switchgear_cleaning_record = workflow.field_gate(
    "ops.manage switchgear_cleaning_record scheduled completed cubicles_cleaned "
    "< cubicles_planned cubicle_cleaning_short|cubicles cleaned below cubicles "
    "planned"
)
