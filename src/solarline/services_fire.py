"""
Fire safety workflows: DC arcs and hot batteries are the fire load: assessments,
isolators, runaway plans and fire breaks stay current.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def issue_fire_assessment(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a fire risk assessment to issued when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "fire_risk_assessment", record_id, "draft", "fire_risk_assessment_not_draft"
        )
        if row["risk"] == "high" and int(row["open_actions"]) > 0:
            raise errors.RefusalError("fire_actions_open", "high risk issued with open actions")
        return engine.transition("fire_risk_assessment", record_id, "issued", actor)


def pass_dc_isolator(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a dc isolator inspection to replaced when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "dc_isolator_inspection",
            record_id,
            "inspected",
            "dc_isolator_inspection_not_inspected",
        )
        if int(row["contact_resistance_milliohm"]) > int(row["limit_milliohm"]):
            raise errors.RefusalError(
                "isolator_resistance_high", "contact resistance over stated limit"
            )
        return engine.transition("dc_isolator_inspection", record_id, "replaced", actor)


def approve_runaway_plan(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a thermal runaway plan to approved when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "thermal_runaway_plan", record_id, "draft", "thermal_runaway_plan_not_draft"
        )
        if int(row["separation_m"]) < int(row["required_separation_m"]):
            raise errors.RefusalError(
                "runaway_separation_short", "separation below required distance"
            )
        return engine.transition("thermal_runaway_plan", record_id, "approved", actor)


def close_fire_break(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a fire break inspection to closed when its stated terms hold."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "fire_break_inspection",
            record_id,
            "inspected",
            "fire_break_inspection_not_inspected",
        )
        if int(row["width_m"]) < int(row["required_width_m"]) or int(row["obstruction_count"]) > 0:
            raise errors.RefusalError("fire_break_blocked", "fire break narrow or obstructed")
        return engine.transition("fire_break_inspection", record_id, "closed", actor)
