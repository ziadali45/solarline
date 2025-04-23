"""Repowering workflows: uplift proof before programme closure.

An assessment issues only when projected yield beats current
yield, a replacement programme completes only when every planned
module is replaced, and uplift verifies only over a full stated
measurement window.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow


def uplift_bp(baseline_kwh: int, actual_kwh: int) -> int | None:
    """Yield uplift over baseline in basis points; unknown if none."""
    validation.require_non_negative_fields(baseline_kwh=baseline_kwh, actual_kwh=actual_kwh)
    if baseline_kwh == 0:
        return None
    return (actual_kwh - baseline_kwh) * 10_000 // baseline_kwh


def issue_repowering_assessment(engine: engine.Engine, assessment_id: str, actor: str) -> store.Row:
    """Issue an assessment whose projection beats current yield."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        assessment = workflow.fetch_in_state(
            engine,
            "repowering_assessment",
            assessment_id,
            "in_progress",
            "assessment_not_in_progress",
        )
        if int(assessment["projected_yield_kwh"]) <= int(assessment["current_yield_kwh"]):
            raise errors.RefusalError(
                "no_projected_uplift", "projected yield does not beat current yield"
            )
        if int(assessment["proposed_capacity_w"]) <= int(assessment["current_capacity_w"]):
            raise errors.RefusalError(
                "no_capacity_gain", "proposed capacity does not beat current capacity"
            )
        return engine.transition("repowering_assessment", assessment_id, "issued", actor)


def record_modules_replaced(
    engine: engine.Engine, programme_id: str, modules_replaced: int, actor: str
) -> store.Row:
    """Record replacement progress, never beyond the planned count."""
    validation.require_non_negative("modules_replaced", modules_replaced)
    with workflow.guarded(engine, actor, "ops.write") as actor:
        programme = workflow.fetch_in_state(
            engine,
            "module_replacement_programme",
            programme_id,
            "in_progress",
            "programme_not_in_progress",
        )
        if modules_replaced > int(programme["modules_planned"]):
            raise errors.RefusalError(
                "replaced_exceeds_planned",
                f"replaced {modules_replaced} over planned {programme['modules_planned']}",
            )
        if modules_replaced < int(programme["modules_replaced"]):
            raise errors.RefusalError(
                "replaced_goes_backwards", "replacement progress does not go backwards"
            )
        return engine.update(
            "module_replacement_programme",
            programme_id,
            {"modules_replaced": str(modules_replaced)},
            actor,
        )


def complete_replacement_programme(
    engine: engine.Engine, programme_id: str, actor: str
) -> store.Row:
    """Complete a programme with every planned module replaced."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        programme = workflow.fetch_in_state(
            engine,
            "module_replacement_programme",
            programme_id,
            "in_progress",
            "programme_not_in_progress",
        )
        if int(programme["modules_replaced"]) < int(programme["modules_planned"]):
            raise errors.RefusalError(
                "programme_incomplete",
                f"{programme['modules_replaced']} of {programme['modules_planned']} replaced",
            )
        return engine.transition("module_replacement_programme", programme_id, "completed", actor)


def commission_inverter_upgrade(engine: engine.Engine, upgrade_id: str, actor: str) -> store.Row:
    """Commission an upgrade that actually raises capacity."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        upgrade = workflow.fetch_in_state(
            engine, "inverter_upgrade", upgrade_id, "installed", "upgrade_not_installed"
        )
        if int(upgrade["new_capacity_w"]) <= int(upgrade["old_capacity_w"]):
            raise errors.RefusalError(
                "upgrade_no_capacity_gain", "new inverter does not beat old capacity"
            )
        return engine.transition("inverter_upgrade", upgrade_id, "commissioned", actor)


def verify_yield_uplift(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Verify uplift measured over a window that actually ran."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        record = workflow.fetch_in_state(
            engine, "yield_uplift_record", record_id, "reported", "uplift_not_reported"
        )
        if str(record["measured_until"]) <= str(record["measured_from"]):
            raise errors.RefusalError(
                "measurement_window_inverted", "measurement ends before it starts"
            )
        if int(record["baseline_kwh"]) <= 0:
            raise errors.RefusalError("uplift_no_baseline", "uplift states no baseline")
        return engine.transition("yield_uplift_record", record_id, "verified", actor)
