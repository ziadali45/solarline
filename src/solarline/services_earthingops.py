"""
Earthing operations workflows: Earth resistance tests, electrode checks and bonding
audits keep fault paths proven.
"""

from __future__ import annotations

from solarline import workflow

pass_earth_resistance_test = workflow.gate(
    "engineering.manage",
    "earth_resistance_test",
    "booked",
    "passed",
    lambda row: int(row["resistance_milliohm"]) > int(row["limit_milliohm"]),
    "earth_resistance_over",
    "earth resistance above the limit",
)

verify_electrode_inspection = workflow.gate(
    "ops.manage",
    "electrode_inspection",
    "planned",
    "verified",
    lambda row: int(row["electrodes_failed"]) > int(row["electrodes_checked"]),
    "failed_electrodes_over",
    "failed electrodes above electrodes checked",
)

pass_bonding_audit = workflow.gate(
    "engineering.manage",
    "bonding_audit",
    "scheduled",
    "passed",
    lambda row: int(row["bonds_missing"]) > int(row["bonds_checked"]),
    "missing_bonds_over",
    "missing bonds above bonds checked",
)

verify_lightning_down_conductor_check = workflow.gate(
    "ops.manage",
    "lightning_down_conductor_check",
    "planned",
    "verified",
    lambda row: int(row["conductors_damaged"]) > int(row["conductors_checked"]),
    "damaged_conductors_over",
    "damaged conductors above conductors checked",
)

complete_earth_grid_extension = workflow.gate(
    "engineering.manage",
    "earth_grid_extension",
    "open",
    "completed",
    lambda row: int(row["metres_added"]) < int(row["metres_planned"]),
    "earth_extension_short",
    "earth grid added below metres planned",
)
