"""Earthing operations workflows: Earth resistance tests, electrode checks and bonding
audits keep fault paths proven."""

from __future__ import annotations

from solarline import workflow

pass_earth_resistance_test = workflow.field_gate(
    "engineering.manage earth_resistance_test booked passed resistance_milliohm "
    "> limit_milliohm earth_resistance_over|earth resistance above the limit"
)

verify_electrode_inspection = workflow.field_gate(
    "ops.manage electrode_inspection planned verified electrodes_failed > "
    "electrodes_checked failed_electrodes_over|failed electrodes above "
    "electrodes checked"
)

pass_bonding_audit = workflow.field_gate(
    "engineering.manage bonding_audit scheduled passed bonds_missing > "
    "bonds_checked missing_bonds_over|missing bonds above bonds checked"
)

verify_lightning_down_conductor_check = workflow.field_gate(
    "ops.manage lightning_down_conductor_check planned verified "
    "conductors_damaged > conductors_checked damaged_conductors_over|damaged "
    "conductors above conductors checked"
)

complete_earth_grid_extension = workflow.field_gate(
    "engineering.manage earth_grid_extension open completed metres_added < "
    "metres_planned earth_extension_short|earth grid added below metres planned"
)
