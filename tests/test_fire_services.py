"""Fire safety workflow gates assert outcomes."""

from solarline import services_fire
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_dc_isolator_inspection,
    make_fire_break_inspection,
    make_fire_risk_assessment,
    make_thermal_runaway_plan,
)


def test_issue_fire_assessment_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_fire_risk_assessment,
        services_fire.issue_fire_assessment,
        "fire_risk_assessment",
        "r8fire1bad",
        "r8fire1",
        "fire_actions_open",
        "issued",
        path=(),
        bad={"risk": "high", "open_actions": "3"},
        good={"assessed_on": "2027-08-15"},
    )


def test_pass_dc_isolator_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_dc_isolator_inspection,
        services_fire.pass_dc_isolator,
        "dc_isolator_inspection",
        "r8fire2bad",
        "r8fire2",
        "isolator_resistance_high",
        "passed",
        path=("inspected",),
        bad={"contact_resistance_milliohm": "90"},
        good={"isolator_ref": "ISO-1-2"},
    )


def test_approve_runaway_plan_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_thermal_runaway_plan,
        services_fire.approve_runaway_plan,
        "thermal_runaway_plan",
        "r8fire3bad",
        "r8fire3",
        "runaway_separation_short",
        "approved",
        path=(),
        bad={"separation_m": "2"},
        good={"battery_kwh": "216"},
    )


def test_close_fire_break_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_fire_break_inspection,
        services_fire.close_fire_break,
        "fire_break_inspection",
        "r8fire4bad",
        "r8fire4",
        "fire_break_blocked",
        "closed",
        path=("inspected",),
        bad={"obstruction_count": "1"},
        good={"inspected_on": "2027-08-15"},
    )
