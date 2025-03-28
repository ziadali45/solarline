"""Water workflows: attenuation proof, consent currency, silt care.

A drainage plan approves only when its attenuation covers the
design event runoff, a consent grants only inside its own dates,
and a silt inspection moves the next due day by the stated
interval in the same transaction.
"""

from __future__ import annotations

import datetime

from solarline import drainage_math, engine, errors, store, validation, workflow

DESIGN_STORM_MINUTES = 360
TURBIDITY_LIMIT_NTU_X10 = 250
PH_MIN_X100 = 600
PH_MAX_X100 = 900


def approve_drainage_plan(engine: engine.Engine, plan_id: str, actor: str) -> store.Row:
    """Approve a plan whose attenuation covers design-event runoff."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        plan = workflow.fetch_in_state(engine, "drainage_plan", plan_id, "draft", "plan_not_draft")
        required = drainage_math.required_attenuation_m3(
            int(plan["impermeable_area_m2"]),
            int(plan["design_rainfall_mm"]),
            int(plan["discharge_limit_lps"]),
            DESIGN_STORM_MINUTES,
        )
        shortfall = drainage_math.attenuation_shortfall_m3(int(plan["attenuation_m3"]), required)
        if shortfall:
            raise errors.RefusalError(
                "attenuation_shortfall",
                f"attenuation short by {shortfall}m3 of {required}m3 required",
            )
        return engine.transition("drainage_plan", plan_id, "approved", actor)


def issue_flood_assessment(engine: engine.Engine, assessment_id: str, actor: str) -> store.Row:
    """Issue a flood assessment for a stated design event."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        assessment = workflow.fetch_in_state(
            engine, "flood_risk_assessment", assessment_id, "in_progress", "flood_not_in_progress"
        )
        if int(assessment["design_event_years"]) < 20:
            raise errors.RefusalError(
                "design_event_too_small",
                "flood design event under twenty years is not a design basis",
            )
        return engine.transition("flood_risk_assessment", assessment_id, "issued", actor)


def grant_watercourse_consent(engine: engine.Engine, consent_id: str, actor: str) -> store.Row:
    """Grant a consent whose expiry follows its grant day."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        consent = workflow.fetch_in_state(
            engine, "watercourse_consent", consent_id, "applied", "consent_not_applied"
        )
        if str(consent["expires_on"]) <= str(consent["granted_on"]):
            raise errors.RefusalError(
                "consent_dates_unordered", "consent expires before it is granted"
            )
        return engine.transition("watercourse_consent", consent_id, "granted", actor)


def inspect_silt_control(
    engine: engine.Engine, control_id: str, inspected_on: str, interval_days: int, actor: str
) -> store.Row:
    """Inspect a silt control and set its next inspection day."""
    day = validation.parse_date("inspected_on", inspected_on)
    if interval_days <= 0:
        raise errors.InputError("bad_value", "interval_days must be positive")
    with workflow.guarded(engine, actor, "ops.write") as actor:
        control = engine.store.fetch_required("silt_control", control_id)
        if control["state"] not in ("installed", "inspected"):
            raise errors.RefusalError("silt_not_inspectable", f"silt control is {control['state']}")
        next_due = (
            datetime.date.fromisoformat(day) + datetime.timedelta(days=interval_days)
        ).isoformat()
        engine.update("silt_control", control_id, {"inspection_due_on": next_due}, actor)
        if control["state"] == "installed":
            return engine.transition("silt_control", control_id, "inspected", actor)
        return engine.show("silt_control", control_id, actor)


def report_water_quality(engine: engine.Engine, sample_id: str, actor: str) -> store.Row:
    """Report a sample whose verdict matches turbidity and pH bands."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        sample = workflow.fetch_in_state(
            engine, "water_quality_sample", sample_id, "analysed", "sample_not_analysed"
        )
        expected = water_quality_verdict(int(sample["turbidity_ntu_x10"]), int(sample["ph_x100"]))
        if str(sample["verdict"]) != expected:
            raise errors.RefusalError(
                "water_verdict_mismatch",
                f"measurements earn verdict {expected}, not {sample['verdict']}",
            )
        return engine.transition("water_quality_sample", sample_id, "reported", actor)


def water_quality_verdict(turbidity_ntu_x10: int, ph_x100: int) -> str:
    """Verdict turbidity and pH earn against stated bands."""
    validation.require_non_negative_fields(turbidity_ntu_x10=turbidity_ntu_x10, ph_x100=ph_x100)
    if turbidity_ntu_x10 > TURBIDITY_LIMIT_NTU_X10 or not PH_MIN_X100 <= ph_x100 <= PH_MAX_X100:
        return "fail"
    if turbidity_ntu_x10 > TURBIDITY_LIMIT_NTU_X10 - 50:
        return "marginal"
    return "pass"
