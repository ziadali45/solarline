"""Quality workflows: calibration gates and structural sign-off.

A tool past its calibration due day cannot leave the store, a
renewed calibration moves the tool due day in the same transaction
that records the certificate, and a structural assessment with a
fail verdict is never issued as if the roof had passed.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow


def checkout_tool(
    engine: engine.Engine, tool_id: str, location: str, as_of: str, actor: str
) -> store.Row:
    """Check an available tool out to a stated location, in calibration."""
    day = validation.parse_date("as_of", as_of)
    if not location.strip():
        raise errors.InputError("bad_value", "location must not be blank")
    with workflow.guarded(engine, actor, "ops.write") as actor:
        tool = workflow.fetch_in_state(
            engine, "tool_asset", tool_id, "available", "tool_not_available"
        )
        if str(tool["calibration_due_on"]) < day:
            raise errors.RefusalError(
                "tool_calibration_lapsed",
                f"calibration due {tool['calibration_due_on']}",
            )
        engine.update("tool_asset", tool_id, {"location": location.strip()}, actor)
        return engine.transition("tool_asset", tool_id, "checked_out", actor)


def return_tool(engine: engine.Engine, tool_id: str, actor: str) -> store.Row:
    """Return a checked-out tool to the store."""
    with workflow.guarded(engine, actor, "ops.write") as actor:
        workflow.fetch_in_state(
            engine, "tool_asset", tool_id, "checked_out", "tool_not_checked_out"
        )
        engine.update("tool_asset", tool_id, {"location": "store"}, actor)
        return engine.transition("tool_asset", tool_id, "available", actor)


def renew_calibration(
    engine: engine.Engine,
    tool_id: str,
    certificate_id: str,
    calibrated_on: str,
    due_on: str,
    lab: str,
    actor: str,
) -> store.Row:
    """Record a passing certificate and move the tool due day together."""
    calibrated = validation.parse_date("calibrated_on", calibrated_on)
    due = validation.parse_date("due_on", due_on)
    if due <= calibrated:
        raise errors.RefusalError(
            "calibration_period_inverted", "calibration falls due before it is done"
        )
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        tool = engine.store.fetch_required("tool_asset", tool_id)
        if tool["state"] == "retired":
            raise errors.RefusalError("tool_retired", "a retired tool is not recalibrated")
        certificate = engine.create(
            "calibration_certificate",
            certificate_id,
            {
                "instrument": str(tool["name"]),
                "serial": str(tool["serial"]),
                "calibrated_on": calibrated,
                "due_on": due,
                "lab": lab,
                "result": "pass",
            },
            actor,
        )
        engine.update("tool_asset", tool_id, {"calibration_due_on": due}, actor)
        if tool["state"] == "in_calibration":
            engine.transition("tool_asset", tool_id, "available", actor)
        return certificate


def report_lab_test(engine: engine.Engine, lab_test_id: str, actor: str) -> store.Row:
    """Report a received lab test with its measured value stated."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        test = workflow.fetch_in_state(
            engine, "lab_test", lab_test_id, "received", "lab_test_not_received"
        )
        if not str(test["unit"]).strip():
            raise errors.RefusalError("lab_test_unit_missing", "measured value states no unit")
        return engine.transition("lab_test", lab_test_id, "reported", actor)


def issue_structural(engine: engine.Engine, assessment_id: str, actor: str) -> store.Row:
    """Issue a structural assessment that did not fail its load case."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        assessment = workflow.fetch_in_state(
            engine,
            "structural_assessment",
            assessment_id,
            "in_progress",
            "assessment_not_in_progress",
        )
        if assessment["verdict"] == "fail":
            raise errors.RefusalError(
                "structural_verdict_fail", "a failed structure is not issued as passed"
            )
        if int(assessment["design_load_pa"]) <= 0:
            raise errors.RefusalError("structural_load_missing", "design load must be positive")
        return engine.transition("structural_assessment", assessment_id, "issued", actor)


def expire_certificates(engine: engine.Engine, as_of: str, actor: str) -> dict[str, object]:
    """Expire issued certificates past their due day; idempotent sweep."""
    day = validation.parse_date("as_of", as_of)
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        rows = engine.store.query(
            "SELECT id FROM calibration_certificate "
            "WHERE state = 'issued' AND due_on < ? ORDER BY due_on",
            (day,),
        )
        expired = [
            str(engine.transition("calibration_certificate", str(r["id"]), "expired", actor)["id"])
            for r in rows
        ]
        return {"as_of": day, "expired": expired, "count": len(expired)}
