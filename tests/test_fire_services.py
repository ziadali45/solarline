"""Fire safety workflow gates assert outcomes."""

from solarline import services_fire
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_dc_isolator_inspection,
    make_fire_break_inspection,
    make_fire_risk_assessment,
    make_thermal_runaway_plan,
)


def test_issue_fire_assessment_gate(seeded_engine: Engine) -> None:
    make_fire_risk_assessment(seeded_engine, "r8fire1bad", risk="high", open_actions="3")
    with assert_refusal("fire_actions_open"):
        services_fire.issue_fire_assessment(seeded_engine, "r8fire1bad", "boss")
    make_fire_risk_assessment(seeded_engine, "r8fire1", assessed_on="2027-08-15")
    done = services_fire.issue_fire_assessment(seeded_engine, "r8fire1", "boss")
    assert done["state"] == "issued"


def test_pass_dc_isolator_gate(seeded_engine: Engine) -> None:
    make_dc_isolator_inspection(seeded_engine, "r8fire2bad", contact_resistance_milliohm="90")
    seeded_engine.transition("dc_isolator_inspection", "r8fire2bad", "inspected", "boss")
    with assert_refusal("isolator_resistance_high"):
        services_fire.pass_dc_isolator(seeded_engine, "r8fire2bad", "boss")
    make_dc_isolator_inspection(seeded_engine, "r8fire2", isolator_ref="ISO-1-2")
    seeded_engine.transition("dc_isolator_inspection", "r8fire2", "inspected", "boss")
    done = services_fire.pass_dc_isolator(seeded_engine, "r8fire2", "boss")
    assert done["state"] == "passed"


def test_approve_runaway_plan_gate(seeded_engine: Engine) -> None:
    make_thermal_runaway_plan(seeded_engine, "r8fire3bad", separation_m="2")
    with assert_refusal("runaway_separation_short"):
        services_fire.approve_runaway_plan(seeded_engine, "r8fire3bad", "boss")
    make_thermal_runaway_plan(seeded_engine, "r8fire3", battery_kwh="216")
    done = services_fire.approve_runaway_plan(seeded_engine, "r8fire3", "boss")
    assert done["state"] == "approved"


def test_close_fire_break_gate(seeded_engine: Engine) -> None:
    make_fire_break_inspection(seeded_engine, "r8fire4bad", obstruction_count="1")
    seeded_engine.transition("fire_break_inspection", "r8fire4bad", "inspected", "boss")
    with assert_refusal("fire_break_blocked"):
        services_fire.close_fire_break(seeded_engine, "r8fire4bad", "boss")
    make_fire_break_inspection(seeded_engine, "r8fire4", inspected_on="2027-08-15")
    seeded_engine.transition("fire_break_inspection", "r8fire4", "inspected", "boss")
    done = services_fire.close_fire_break(seeded_engine, "r8fire4", "boss")
    assert done["state"] == "closed"
