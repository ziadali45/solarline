"""
Carbon accounting workflows: Avoided emissions are claimed only from metered generation,
and embodied carbon is stated per module batch.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def verify_carbon_inventory(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a carbon inventory to verified when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "carbon_inventory",
        record_id,
        "draft",
        "verified",
        lambda row: int(row["scope1_kg"]) + int(row["scope2_kg"]) + int(row["scope3_kg"]) <= 0,
        "carbon_inventory_empty",
        "inventory states no emissions in any scope",
    )


def accept_embodied_carbon(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a embodied carbon record to accepted when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "embodied_carbon_record",
        record_id,
        "checked",
        "accepted",
        lambda row: (
            int(row["module_count"]) * int(row["kg_per_module"]) != int(row["declared_total_kg"])
        ),
        "embodied_carbon_mismatch",
        "declared total is not modules times per-module carbon",
    )


def retire_offset(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a offset retirement to retired when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "commercial.manage",
        "offset_retirement",
        record_id,
        "purchased",
        "retired",
        lambda row: int(row["tonnes"]) <= 0,
        "offset_tonnes_invalid",
        "retirement states no tonnes",
    )


def issue_avoided_statement(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a avoided emissions statement to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "avoided_emissions_statement",
        record_id,
        "draft",
        "issued",
        lambda row: (
            int(row["generation_mwh"]) * int(row["grid_factor_kg_per_mwh"])
            != int(row["avoided_kg"])
        ),
        "avoided_emissions_mismatch",
        "avoided carbon is not generation times grid factor",
    )
