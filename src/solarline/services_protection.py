"""Protection workflows: measured verdicts and inspection currency.

Earthing verdicts follow measured resistance against its limit,
arc-flash PPE category follows incident energy bands, and a
lightning inspection moves the next due day by stated interval.
"""

from __future__ import annotations

import datetime

from solarline import engine, errors, store, validation, workflow


def earthing_verdict(resistance_milliohm: int, limit_milliohm: int) -> str:
    """Verdict a measured earth resistance earns against its limit."""
    validation.require_non_negative_fields(
        resistance_milliohm=resistance_milliohm, limit_milliohm=limit_milliohm
    )
    if resistance_milliohm > limit_milliohm:
        return "fail"
    if resistance_milliohm > limit_milliohm * 9 // 10:
        return "marginal"
    return "pass"


def ppe_category(incident_energy_cal_x100: int) -> str:
    """PPE category incident energy earns, in hundredths of a calorie."""
    validation.require_non_negative("incident_energy_cal_x100", incident_energy_cal_x100)
    if incident_energy_cal_x100 <= 400:
        return "cat1"
    if incident_energy_cal_x100 <= 800:
        return "cat2"
    if incident_energy_cal_x100 <= 2500:
        return "cat3"
    return "cat4"


def verify_earthing_test(engine: engine.Engine, test_id: str, actor: str) -> store.Row:
    """Verify a recorded earthing test whose verdict matches."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        test = workflow.fetch_in_state(
            engine, "earthing_test", test_id, "recorded", "test_not_recorded"
        )
        expected = earthing_verdict(int(test["resistance_milliohm"]), int(test["limit_milliohm"]))
        if str(test["verdict"]) != expected:
            raise errors.RefusalError(
                "earthing_verdict_mismatch",
                f"measurement earns verdict {expected}, not {test['verdict']}",
            )
        return engine.transition("earthing_test", test_id, "verified", actor)


def issue_arc_flash_study(engine: engine.Engine, study_id: str, actor: str) -> store.Row:
    """Issue a study whose PPE category matches incident energy."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        study = workflow.fetch_in_state(
            engine, "arc_flash_study", study_id, "in_progress", "study_not_in_progress"
        )
        expected = ppe_category(int(study["incident_energy_cal_x100"]))
        if str(study["ppe_category"]) != expected:
            raise errors.RefusalError(
                "ppe_category_mismatch",
                f"incident energy earns {expected}, not {study['ppe_category']}",
            )
        if int(study["working_distance_mm"]) <= 0:
            raise errors.RefusalError(
                "study_no_distance", "arc-flash study states no working distance"
            )
        return engine.transition("arc_flash_study", study_id, "issued", actor)


def inspect_lightning_protection(
    engine: engine.Engine, record_id: str, inspected_on: str, interval_days: int, actor: str
) -> store.Row:
    """Inspect lightning protection and set its next due day."""
    day = validation.parse_date("inspected_on", inspected_on)
    if interval_days <= 0:
        raise errors.InputError("bad_value", "interval_days must be positive")
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        record = engine.store.fetch_required("lightning_protection", record_id)
        if record["state"] not in ("installed", "inspected"):
            raise errors.RefusalError(
                "protection_not_inspectable", f"lightning protection is {record['state']}"
            )
        if int(record["air_terminal_count"]) <= 0:
            raise errors.RefusalError(
                "protection_no_terminals", "lightning protection states no air terminals"
            )
        next_due = (
            datetime.date.fromisoformat(day) + datetime.timedelta(days=interval_days)
        ).isoformat()
        engine.update("lightning_protection", record_id, {"inspection_due_on": next_due}, actor)
        if record["state"] == "installed":
            return engine.transition("lightning_protection", record_id, "inspected", actor)
        return engine.show("lightning_protection", record_id, actor)


def replace_surge_device(engine: engine.Engine, device_id: str, actor: str) -> store.Row:
    """Replace a degraded surge device with its rating stated."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        device = workflow.fetch_in_state(
            engine, "surge_device", device_id, "degraded", "device_not_degraded"
        )
        if int(device["rating_ka"]) <= 0:
            raise errors.RefusalError("device_unrated", "surge device states no rating")
        return engine.transition("surge_device", device_id, "replaced", actor)
