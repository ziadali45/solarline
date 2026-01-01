"""
Carbon accounting workflows: Avoided emissions are claimed only from metered generation,
and embodied carbon is stated per module batch.
"""

from __future__ import annotations

from solarline import workflow

verify_carbon_inventory = workflow.gate(
    "engineering.manage",
    "carbon_inventory",
    "draft",
    "verified",
    lambda row: int(row["scope1_kg"]) + int(row["scope2_kg"]) + int(row["scope3_kg"]) <= 0,
    "carbon_inventory_empty",
    "inventory states no emissions in any scope",
)

accept_embodied_carbon = workflow.gate(
    "engineering.manage",
    "embodied_carbon_record",
    "checked",
    "accepted",
    lambda row: (
        int(row["module_count"]) * int(row["kg_per_module"]) != int(row["declared_total_kg"])
    ),
    "embodied_carbon_mismatch",
    "declared total is not modules times per-module carbon",
)

retire_offset = workflow.gate(
    "commercial.manage",
    "offset_retirement",
    "purchased",
    "retired",
    lambda row: int(row["tonnes"]) <= 0,
    "offset_tonnes_invalid",
    "retirement states no tonnes",
)

issue_avoided_statement = workflow.gate(
    "engineering.manage",
    "avoided_emissions_statement",
    "draft",
    "issued",
    lambda row: (
        int(row["generation_mwh"]) * int(row["grid_factor_kg_per_mwh"]) != int(row["avoided_kg"])
    ),
    "avoided_emissions_mismatch",
    "avoided carbon is not generation times grid factor",
)
