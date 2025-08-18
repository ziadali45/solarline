"""
Weather resilience workflows: Snow, wind and hail loads are assessed against the
mounting, and storm damage is inspected before re-energising.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def issue_snow_assessment(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a snow load assessment to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "snow_load_assessment",
        record_id,
        "draft",
        "issued",
        lambda row: (
            int(row["design_snow_kg_m2"]) * int(row["drift_factor_bp"])
            > int(row["module_rating_kg_m2"]) * 10000
        ),
        "snow_over_rating",
        "drifted snow load exceeds module rating",
    )


def pass_wind_uplift(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a wind uplift test to passed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "wind_uplift_test",
        record_id,
        "performed",
        "passed",
        lambda row: (
            int(row["applied_pa"]) < int(row["design_pa"]) or int(row["clamp_failures"]) > 0
        ),
        "wind_uplift_failed",
        "test pressure under design or clamps failed",
    )


def verify_hail_resistance(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a hail resistance record to verified when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "hail_resistance_record",
        record_id,
        "recorded",
        "verified",
        lambda row: int(row["stone_mm"]) < int(row["required_mm"]) or int(row["cracked_cells"]) > 0,
        "hail_resistance_failed",
        "stone under required size or cells cracked",
    )


def clear_storm_damage(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a storm damage inspection to cleared when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "storm_damage_inspection",
        record_id,
        "inspected",
        "cleared",
        lambda row: int(row["damaged_modules"]) > 0 and int(row["isolated_strings"]) == 0,
        "storm_damage_not_isolated",
        "damaged modules cleared without isolating strings",
    )
