"""
Water operations workflows: Panel washing water, borehole abstraction, runoff sampling
and tank levels keep water use permitted.
"""

from __future__ import annotations

from solarline import workflow

verify_wash_water = workflow.gate(
    "ops.manage",
    "wash_water_record",
    "recorded",
    "verified",
    lambda row: int(row["litres"]) > int(row["permitted_litres"]),
    "wash_water_over_permit",
    "wash water exceeds permitted volume",
)

report_abstraction = workflow.gate(
    "ops.manage",
    "borehole_abstraction",
    "recorded",
    "reported",
    lambda row: int(row["cubic_metres"]) > int(row["limit_m3"]),
    "abstraction_over_limit",
    "abstraction exceeds licence limit",
)

report_runoff_sample = workflow.gate(
    "engineering.manage",
    "runoff_sample",
    "analysed",
    "reported",
    lambda row: row["verdict"] == "pass" and int(row["sediment_mg_l"]) > int(row["limit_mg_l"]),
    "runoff_verdict_mismatch",
    "pass verdict above sediment limit",
)

review_tank_level = workflow.gate(
    "ops.manage",
    "water_tank_level",
    "measured",
    "reviewed",
    lambda row: int(row["level_bp"]) < int(row["minimum_bp"]),
    "tank_level_low",
    "tank level below operating minimum",
)
