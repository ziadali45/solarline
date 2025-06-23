"""
Roofing and mounting substrate workflows: The roof carries the array for decades:
condition, load, penetrations and membrane are surveyed before rails land.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def issue_roof_survey(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a roof condition survey to issued when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "roof_condition_survey",
            record_id,
            "surveyed",
            "roof_condition_survey_not_surveyed",
        )
        if row["verdict"] == "sound" and int(row["remaining_life_years"]) < 15:
            raise errors.RefusalError(
                "roof_life_too_short", "sound verdict on a roof with under fifteen years left"
            )
        return engine.transition("roof_condition_survey", record_id, "issued", actor)


def approve_roof_load(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a roof load assessment to approved when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "roof_load_assessment", record_id, "checked", "roof_load_assessment_not_checked"
        )
        if int(row["dead_load_kg_m2"]) + int(row["snow_load_kg_m2"]) > int(row["capacity_kg_m2"]):
            raise errors.RefusalError(
                "roof_overloaded", "dead plus snow load exceeds stated roof capacity"
            )
        return engine.transition("roof_load_assessment", record_id, "approved", actor)


def seal_penetrations(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a penetration detail to sealed when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "penetration_detail", record_id, "installed", "penetration_detail_not_installed"
        )
        if int(row["sealed_count"]) < int(row["penetration_count"]):
            raise errors.RefusalError(
                "penetrations_unsealed", "sealed count below penetration count"
            )
        return engine.transition("penetration_detail", record_id, "sealed", actor)


def close_membrane_inspection(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a membrane inspection to closed when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "membrane_inspection",
            record_id,
            "inspected",
            "membrane_inspection_not_inspected",
        )
        if int(row["seam_failures"]) > 0:
            raise errors.RefusalError(
                "membrane_seams_failed", "seam failures stay open until repaired"
            )
        return engine.transition("membrane_inspection", record_id, "closed", actor)
