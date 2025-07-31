"""
Electrical design review workflows: Designs are checked before they are built: reviews,
cable schedules, protection coordination and earthing.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def approve_design_review(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a electrical design review to approved when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "electrical_design_review",
        record_id,
        "in_review",
        "approved",
        lambda row: int(row["open_comments"]) > 0,
        "design_comments_open",
        "design approved with open review comments",
    )


def issue_cable_schedule(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a cable schedule to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "cable_schedule",
        record_id,
        "checked",
        "issued",
        lambda row: int(row["voltage_drop_bp"]) > int(row["limit_bp"]),
        "voltage_drop_over_limit",
        "voltage drop exceeds stated limit",
    )


def issue_coordination_study(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a protection coordination study to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "protection_coordination_study",
        record_id,
        "draft",
        "issued",
        lambda row: (
            int(row["breaker_rating_a"]) < int(row["fault_current_a"])
            or int(row["grading_margin_ms"]) < 100
        ),
        "coordination_inadequate",
        "breaker under fault current or grading margin thin",
    )


def approve_earthing_design(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a earthing design to approved when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "earthing_design",
        record_id,
        "draft",
        "approved",
        lambda row: int(row["calculated_milliohm"]) > int(row["target_milliohm"]),
        "earthing_over_target",
        "calculated resistance above target",
    )
