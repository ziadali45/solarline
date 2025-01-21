"""Environmental workflows: survey issue and verdict consistency.

A noise verdict must agree with the measured level against its
limit, a biodiversity action completes only with the day it was
delivered, and a habitat survey issues only once species were
actually counted.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow


def noise_verdict(measured_db_x10: int, limit_db_x10: int) -> str:
    """Verdict a measured level earns against its stated limit."""
    validation.require_non_negative_fields(
        measured_db_x10=measured_db_x10, limit_db_x10=limit_db_x10
    )
    if measured_db_x10 > limit_db_x10:
        return "fail"
    if measured_db_x10 > limit_db_x10 - 20:
        return "marginal"
    return "pass"


def issue_habitat_survey(engine: engine.Engine, survey_id: str, actor: str) -> store.Row:
    """Issue a habitat survey that counted species on the ground."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        survey = workflow.fetch_in_state(
            engine, "habitat_survey", survey_id, "in_progress", "survey_not_in_progress"
        )
        if int(survey["species_count"]) <= 0:
            raise errors.RefusalError("survey_no_species", "habitat survey counted no species")
        return engine.transition("habitat_survey", survey_id, "issued", actor)


def complete_biodiversity(
    engine: engine.Engine, action_id: str, completed_on: str, actor: str
) -> store.Row:
    """Complete a biodiversity action, recording the delivery day."""
    day = validation.parse_date("completed_on", completed_on)
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        action = workflow.fetch_in_state(
            engine, "biodiversity_action", action_id, "in_progress", "action_not_in_progress"
        )
        if int(action["area_m2"]) <= 0:
            raise errors.RefusalError("action_no_area", "biodiversity action states no area")
        engine.update("biodiversity_action", action_id, {"completed_on": day}, actor)
        return engine.transition("biodiversity_action", action_id, "completed", actor)


def report_noise(engine: engine.Engine, assessment_id: str, actor: str) -> store.Row:
    """Report a noise assessment whose verdict matches its measurement."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        assessment = workflow.fetch_in_state(
            engine, "noise_assessment", assessment_id, "commissioned", "noise_not_commissioned"
        )
        expected = noise_verdict(
            int(assessment["measured_db_x10"]), int(assessment["limit_db_x10"])
        )
        if str(assessment["verdict"]) != expected:
            raise errors.RefusalError(
                "noise_verdict_mismatch",
                f"measurement earns verdict {expected}, not {assessment['verdict']}",
            )
        return engine.transition("noise_assessment", assessment_id, "reported", actor)


def report_glare(engine: engine.Engine, assessment_id: str, actor: str) -> store.Row:
    """Report a glare assessment; aviation receptors get no marginal."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        assessment = workflow.fetch_in_state(
            engine, "glare_assessment", assessment_id, "commissioned", "glare_not_commissioned"
        )
        aviation_glare = (
            assessment["receptor_kind"] == "aviation" and int(assessment["minutes_per_year"]) > 0
        )
        if aviation_glare and assessment["verdict"] != "fail":
            raise errors.RefusalError(
                "glare_aviation_verdict",
                "any aviation glare minutes earn a fail verdict",
            )
        return engine.transition("glare_assessment", assessment_id, "reported", actor)


def flag_overdue_biodiversity(engine: engine.Engine, as_of: str, actor: str) -> dict[str, object]:
    """Flag biodiversity actions past due; idempotent sweep."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        rows = engine.store.query(
            "SELECT id FROM biodiversity_action "
            "WHERE state IN ('planned', 'in_progress') AND due_on < ? ORDER BY due_on",
            (day,),
        )
        flagged = [
            str(engine.transition("biodiversity_action", str(r["id"]), "overdue", actor)["id"])
            for r in rows
        ]
        return {"as_of": day, "flagged": flagged, "count": len(flagged)}
