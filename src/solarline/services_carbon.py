"""
Carbon accounting workflows: Avoided emissions are claimed only from metered generation,
and embodied carbon is stated per module batch.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def verify_carbon_inventory(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a carbon inventory to verified when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "carbon_inventory", record_id, "draft", "carbon_inventory_not_draft"
        )
        if int(row["scope1_kg"]) + int(row["scope2_kg"]) + int(row["scope3_kg"]) <= 0:
            raise errors.RefusalError(
                "carbon_inventory_empty", "inventory states no emissions in any scope"
            )
        return engine.transition("carbon_inventory", record_id, "verified", actor)


def accept_embodied_carbon(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a embodied carbon record to accepted when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "embodied_carbon_record",
            record_id,
            "checked",
            "embodied_carbon_record_not_checked",
        )
        if int(row["module_count"]) * int(row["kg_per_module"]) != int(row["declared_total_kg"]):
            raise errors.RefusalError(
                "embodied_carbon_mismatch", "declared total is not modules times per-module carbon"
            )
        return engine.transition("embodied_carbon_record", record_id, "accepted", actor)


def retire_offset(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a offset retirement to retired when its stated terms hold."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "offset_retirement", record_id, "purchased", "offset_retirement_not_purchased"
        )
        if int(row["tonnes"]) <= 0:
            raise errors.RefusalError("offset_tonnes_invalid", "retirement states no tonnes")
        return engine.transition("offset_retirement", record_id, "retired", actor)


def issue_avoided_statement(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a avoided emissions statement to issued when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "avoided_emissions_statement",
            record_id,
            "draft",
            "avoided_emissions_statement_not_draft",
        )
        if int(row["generation_mwh"]) * int(row["grid_factor_kg_per_mwh"]) != int(
            row["avoided_kg"]
        ):
            raise errors.RefusalError(
                "avoided_emissions_mismatch", "avoided carbon is not generation times grid factor"
            )
        return engine.transition("avoided_emissions_statement", record_id, "issued", actor)
