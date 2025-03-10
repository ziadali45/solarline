"""Obsolescence workflows: cover arithmetic and deadlines."""

import pytest

from solarline import errors, services_obsolescence
from solarline.engine import Engine
from tests.conftest import (
    make_last_time_buy,
    make_obsolescence_notice,
    make_spare_forecast,
    make_supersession,
)


def test_expected_demand_rounds_up() -> None:
    assert services_obsolescence.expected_demand(240, 180, 15) == 65
    assert services_obsolescence.expected_demand(100, 100, 1) == 1
    assert services_obsolescence.expected_demand(0, 500, 10) == 0


def test_approve_last_time_buy_deadline(seeded_engine: Engine) -> None:
    make_obsolescence_notice(seeded_engine)
    make_last_time_buy(seeded_engine, order_by_on="2027-12-15")
    with pytest.raises(errors.RefusalError) as caught:
        services_obsolescence.approve_last_time_buy(seeded_engine, "ltb1", "boss")
    assert caught.value.code == "order_after_last_day"
    make_last_time_buy(seeded_engine, "ltb2")
    approved = services_obsolescence.approve_last_time_buy(seeded_engine, "ltb2", "boss")
    assert approved["state"] == "approved"
    assert approved["quantity"] == 14


def test_issue_forecast_and_shortfall(seeded_engine: Engine) -> None:
    make_spare_forecast(seeded_engine)
    issued = services_obsolescence.issue_spare_forecast(seeded_engine, "fc1", "boss")
    assert issued["state"] == "issued"
    assert services_obsolescence.shortfall(issued) == 56


def test_supersession_compatibility_gate(seeded_engine: Engine) -> None:
    make_supersession(seeded_engine, compatibility="none")
    seeded_engine.transition("supersession", "sup1", "approved", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_obsolescence.make_supersession_effective(seeded_engine, "sup1", "boss")
    assert caught.value.code == "supersession_incompatible"
    make_supersession(seeded_engine, "sup2", old_part_ref="INV-40K-G1")
    seeded_engine.transition("supersession", "sup2", "approved", "boss")
    effective = services_obsolescence.make_supersession_effective(seeded_engine, "sup2", "boss")
    assert effective["state"] == "effective"


def test_action_notice_needs_an_answer(seeded_engine: Engine) -> None:
    make_obsolescence_notice(seeded_engine)
    seeded_engine.transition("obsolescence_notice", "obs1", "assessed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_obsolescence.action_obsolescence_notice(seeded_engine, "obs1", "boss")
    assert caught.value.code == "notice_unanswered"
    make_last_time_buy(seeded_engine)
    services_obsolescence.approve_last_time_buy(seeded_engine, "ltb1", "boss")
    actioned = services_obsolescence.action_obsolescence_notice(seeded_engine, "obs1", "boss")
    assert actioned["state"] == "actioned"
