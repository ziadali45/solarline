"""Field operations services: cleaning completion, vegetation actions."""

from __future__ import annotations

from solarline import audit, errors, permissions, validation
from solarline.engine import Engine
from solarline.store import Row


def complete_cleaning(
    engine: Engine, visit_id: str, completed_on: str, soiling_after_bp: int, actor: str
) -> Row:
    """Complete a cleaning visit with its measured soiling recovery.

    The after measure must not exceed the before measure: a visit that
    leaves the array dirtier is a recording error, not a completion.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    day = validation.parse_date("completed_on", completed_on)
    if soiling_after_bp < 0 or soiling_after_bp > 10000:
        raise errors.RefusalError("bad_value", "soiling_after_bp out of range")
    with engine.store.transaction():
        visit = engine.store.fetch_required("cleaning_visit", visit_id)
        if visit["state"] not in ("scheduled", "in_progress"):
            raise errors.RefusalError("visit_not_open", f"cleaning visit {visit_id} is not open")
        if day < str(visit["scheduled_on"]):
            raise errors.RefusalError("completed_before_scheduled", "completion precedes schedule")
        if soiling_after_bp > int(visit["soiling_before_bp"]):
            raise errors.RefusalError("soiling_worsened", "after measure exceeds before measure")
        if visit["state"] == "scheduled":
            engine.transition("cleaning_visit", visit_id, "in_progress", actor)
        engine.update(
            "cleaning_visit",
            visit_id,
            {"completed_on": day, "soiling_after_bp": str(soiling_after_bp)},
            actor,
        )
        return engine.transition("cleaning_visit", visit_id, "completed", actor)


def open_vegetation_action(
    engine: Engine, survey_id: str, task_id: str, due_on: str, actor: str
) -> Row:
    """Open the follow-up task an issued vegetation survey calls for."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    day = validation.parse_date("due_on", due_on)
    with engine.store.transaction():
        survey = engine.store.fetch_required("vegetation_survey", survey_id)
        if survey["state"] != "issued":
            raise errors.RefusalError(
                "survey_not_issued", f"vegetation survey {survey_id} not issued"
            )
        if survey["action"] not in ("trim", "remove"):
            raise errors.RefusalError("no_action_required", "survey calls for no cutting work")
        if day < str(survey["surveyed_on"]):
            raise errors.RefusalError("due_before_survey", "task due before the survey date")
        task = engine.create(
            "task",
            task_id,
            {
                "title": f"Vegetation {survey['action']} at {survey['site_id']}",
                "due_on": day,
                "priority": "high" if int(survey["shading_loss_bp"]) >= 500 else "normal",
            },
            actor,
        )
        engine.transition("vegetation_survey", survey_id, "action_open", actor)
        return task
