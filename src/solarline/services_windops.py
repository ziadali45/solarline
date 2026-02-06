"""
Wind operations workflows: Anemometer checks, uplift reviews and storm securing keep
arrays rated for wind.
"""

from __future__ import annotations

from solarline import workflow

verify_anemometer_check = workflow.gate(
    "engineering.manage",
    "anemometer_check",
    "planned",
    "verified",
    lambda row: int(row["reading_error_bp"]) > int(row["error_limit_bp"]),
    "anemometer_error_over",
    "anemometer error above the limit",
)

accept_uplift_review = workflow.gate(
    "engineering.manage",
    "uplift_review",
    "draft",
    "accepted",
    lambda row: int(row["resistance_bp"]) < int(row["uplift_demand_bp"]),
    "uplift_resistance_short",
    "uplift resistance below wind demand",
)

verify_storm_securing = workflow.gate(
    "ops.manage",
    "storm_securing",
    "open",
    "verified",
    lambda row: int(row["items_secured"]) < int(row["items_required"]),
    "storm_securing_incomplete",
    "storm items secured below those required",
)

review_wind_damage_survey = workflow.gate(
    "ops.manage",
    "wind_damage_survey",
    "booked",
    "reviewed",
    lambda row: int(row["panels_damaged"]) > int(row["panels_checked"]),
    "wind_damage_over",
    "wind damaged panels above panels checked",
)

complete_clamp_replacement = workflow.gate(
    "ops.manage",
    "clamp_replacement",
    "open",
    "completed",
    lambda row: int(row["clamps_replaced"]) < int(row["clamps_due"]),
    "clamp_replacement_short",
    "clamps replaced below those due",
)
