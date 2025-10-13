"""
Ecology enhancements workflows: Hedgerows, ponds, bat boxes and wildflower strips
deliver the biodiversity the consent promised.
"""

from __future__ import annotations

from solarline import workflow

establish_hedgerow = workflow.gate(
    "ops.manage",
    "hedgerow_planting",
    "planted",
    "established",
    lambda row: int(row["survival_bp"]) < 7000,
    "hedgerow_survival_low",
    "hedgerow survival below establishment threshold",
)

fill_pond = workflow.gate(
    "engineering.manage",
    "pond_creation",
    "dug",
    "filled",
    lambda row: int(row["depth_mm"]) < 600 or int(row["area_m2"]) <= 0,
    "pond_too_shallow",
    "pond depth below habitat minimum",
)

inspect_bat_box = workflow.gate(
    "ops.manage",
    "bat_box",
    "installed",
    "inspected",
    lambda row: int(row["height_m_x10"]) < int(row["minimum_height_m_x10"]),
    "bat_box_low",
    "bat box below minimum height",
)

confirm_wildflower = workflow.gate(
    "ops.manage",
    "wildflower_strip",
    "germinated",
    "flowering",
    lambda row: int(row["species_count"]) < int(row["minimum_species"]),
    "wildflower_species_low",
    "species count below stated minimum",
)
