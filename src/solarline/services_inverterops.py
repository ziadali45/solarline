"""
Inverter operations workflows: Derating, fans, capacitor banks and firmware
configuration keep inverters converting at rating.
"""

from __future__ import annotations

from solarline import workflow

close_derating_event = workflow.gate(
    "engineering.manage",
    "derating_event",
    "reviewed",
    "closed",
    lambda row: int(row["derated_bp"]) > 10000 or int(row["lost_kwh"]) < 0,
    "derating_implausible",
    "derated share over whole output",
)

verify_fan_replacement = workflow.gate(
    "ops.manage",
    "fan_replacement",
    "replaced",
    "verified",
    lambda row: int(row["run_hours"]) <= 0,
    "fan_hours_invalid",
    "replacement states no run hours",
)

accept_capacitor_bank = workflow.gate(
    "engineering.manage",
    "capacitor_bank",
    "tested",
    "accepted",
    lambda row: int(row["capacitance_uf"]) < int(row["minimum_uf"]),
    "capacitance_low",
    "capacitance below stated minimum",
)

verify_firmware_config = workflow.gate(
    "engineering.manage",
    "firmware_config",
    "applied",
    "verified",
    lambda row: int(row["value_w"]) > int(row["rated_w"]),
    "config_over_rating",
    "configured value exceeds inverter rating",
)
