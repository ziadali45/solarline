"""Drone workflows: wind limits, coverage and defect gates."""

import pytest

from solarline import errors, services_drone
from solarline.engine import Engine
from tests.conftest import (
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
    with pytest.raises(errors.RefusalError) as caught:
        services_drone.fly_drone(seeded_engine, "flight1", "boss")
    assert caught.value.code == "wind_limit_exceeded"
    make_drone_flight(seeded_engine, "flight2", flown_on="2027-07-11")
    assert services_drone.fly_drone(seeded_engine, "flight2", "boss")["state"] == "flown"


def test_deliver_thermography_coverage_gate(seeded_engine: Engine) -> None:
    _analysed_survey(seeded_engine, coverage_bp="9100")
    with pytest.raises(errors.RefusalError) as caught:
        services_drone.deliver_thermography(seeded_engine, "therm1", "boss")
    assert caught.value.code == "coverage_below_minimum"


def test_deliver_thermography_critical_defect_gate(seeded_engine: Engine) -> None:
    _analysed_survey(seeded_engine)
    make_defect_finding(seeded_engine, severity="critical")
    with pytest.raises(errors.RefusalError) as caught:
        services_drone.deliver_thermography(seeded_engine, "therm1", "boss")
    assert caught.value.code == "critical_defect_open"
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
    with pytest.raises(errors.RefusalError) as caught:
        services_drone.send_imagery(seeded_engine, "img1", "boss")
    assert caught.value.code == "delivery_checksum_short"
    make_imagery_delivery(seeded_engine, "img2", recipient="ops-team")
    assert services_drone.send_imagery(seeded_engine, "img2", "boss")["state"] == "sent"


def test_hot_spot_rate_bp_exact() -> None:
    assert services_drone.hot_spot_rate_bp(17, 4200) == 40
    assert services_drone.hot_spot_rate_bp(0, 0) is None
    with pytest.raises(errors.RefusalError) as caught:
        services_drone.hot_spot_rate_bp(10, 9)
    assert caught.value.code == "hot_spots_exceed_modules"
