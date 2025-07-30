"""
Fire safety workflows: DC arcs and hot batteries are the fire load: assessments,
isolators, runaway plans and fire breaks stay current.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def issue_fire_assessment(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a fire risk assessment to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "fire_risk_assessment",
        record_id,
        "draft",
        "issued",
        lambda row: row["risk"] == "high" and int(row["open_actions"]) > 0,
        "fire_actions_open",
        "high risk issued with open actions",
    )


def pass_dc_isolator(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a dc isolator inspection to passed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "dc_isolator_inspection",
        record_id,
        "inspected",
        "passed",
        lambda row: int(row["contact_resistance_milliohm"]) > int(row["limit_milliohm"]),
        "isolator_resistance_high",
        "contact resistance over stated limit",
    )


def approve_runaway_plan(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a thermal runaway plan to approved when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "thermal_runaway_plan",
        record_id,
        "draft",
        "approved",
        lambda row: int(row["separation_m"]) < int(row["required_separation_m"]),
        "runaway_separation_short",
        "separation below required distance",
    )


def close_fire_break(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a fire break inspection to closed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "ops.manage",
        "fire_break_inspection",
        record_id,
        "inspected",
        "closed",
        lambda row: (
            int(row["width_m"]) < int(row["required_width_m"]) or int(row["obstruction_count"]) > 0
        ),
        "fire_break_blocked",
        "fire break narrow or obstructed",
    )
