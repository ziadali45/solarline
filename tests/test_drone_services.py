"""Drone workflows: wind limits, coverage and defect gates."""

from solarline import services_drone
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_defect_finding,
    make_drone_flight,
    make_imagery_delivery,
    make_thermography_survey,
)


def _analysed_survey(engine: Engine, **overrides: str) -> None:
    make_drone_flight(engine)
    make_thermography_survey(engine, **overrides)
    engine.transition("thermography_survey", "therm1", "captured", "boss")
    engine.transition("thermography_survey", "therm1", "analysed", "boss")


def test_fly_drone_wind_limit(seeded_engine: Engine) -> None:
    make_drone_flight(seeded_engine, wind_ms_x10="125")
    with assert_refusal("wind_limit_exceeded"):
        services_drone.fly_drone(seeded_engine, "flight1", "boss")
    make_drone_flight(seeded_engine, "flight2", flown_on="2027-07-11")
    assert services_drone.fly_drone(seeded_engine, "flight2", "boss")["state"] == "flown"


def test_deliver_thermography_coverage_gate(seeded_engine: Engine) -> None:
    _analysed_survey(seeded_engine, coverage_bp="9100")
    with assert_refusal("coverage_below_minimum"):
        services_drone.deliver_thermography(seeded_engine, "therm1", "boss")


def test_deliver_thermography_critical_defect_gate(seeded_engine: Engine) -> None:
    _analysed_survey(seeded_engine)
    make_defect_finding(seeded_engine, severity="critical")
    with assert_refusal("critical_defect_open"):
        services_drone.deliver_thermography(seeded_engine, "therm1", "boss")
    seeded_engine.transition("defect_finding", "defect1", "action_agreed", "boss")
    delivered = services_drone.deliver_thermography(seeded_engine, "therm1", "boss")
    assert delivered["state"] == "delivered"
    assert delivered["coverage_bp"] == 9850


def test_resolve_defect_and_send_imagery(seeded_engine: Engine) -> None:
    _analysed_survey(seeded_engine)
    make_defect_finding(seeded_engine)
    seeded_engine.transition("defect_finding", "defect1", "action_agreed", "boss")
    assert services_drone.resolve_defect(seeded_engine, "defect1", "boss")["state"] == "resolved"
    make_imagery_delivery(seeded_engine, checksum="short")
    with assert_refusal("delivery_checksum_short"):
        services_drone.send_imagery(seeded_engine, "img1", "boss")
    make_imagery_delivery(seeded_engine, "img2", recipient="ops-team")
    assert services_drone.send_imagery(seeded_engine, "img2", "boss")["state"] == "sent"


def test_hot_spot_rate_bp_exact() -> None:
    assert services_drone.hot_spot_rate_bp(17, 4200) == 40
    assert services_drone.hot_spot_rate_bp(0, 0) is None
    with assert_refusal("hot_spots_exceed_modules"):
        services_drone.hot_spot_rate_bp(10, 9)
