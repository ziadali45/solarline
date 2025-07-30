"""
Roofing and mounting substrate workflows: The roof carries the array for decades:
condition, load, penetrations and membrane are surveyed before rails land.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def issue_roof_survey(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a roof condition survey to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "roof_condition_survey",
        record_id,
        "surveyed",
        "issued",
        lambda row: row["verdict"] == "sound" and int(row["remaining_life_years"]) < 15,
        "roof_life_too_short",
        "sound verdict on a roof with under fifteen years left",
    )


def approve_roof_load(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a roof load assessment to approved when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "roof_load_assessment",
        record_id,
        "checked",
        "approved",
        lambda row: (
            int(row["dead_load_kg_m2"]) + int(row["snow_load_kg_m2"]) > int(row["capacity_kg_m2"])
        ),
        "roof_overloaded",
        "dead plus snow load exceeds stated roof capacity",
    )


def seal_penetrations(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a penetration detail to sealed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "penetration_detail",
        record_id,
        "installed",
        "sealed",
        lambda row: int(row["sealed_count"]) < int(row["penetration_count"]),
        "penetrations_unsealed",
        "sealed count below penetration count",
    )


def close_membrane_inspection(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a membrane inspection to closed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "membrane_inspection",
        record_id,
        "inspected",
        "closed",
        lambda row: int(row["seam_failures"]) > 0,
        "membrane_seams_failed",
        "seam failures stay open until repaired",
    )
