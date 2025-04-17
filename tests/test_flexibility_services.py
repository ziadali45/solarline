"""Flexibility workflows: compliance and delivery tolerance."""

import pytest

from solarline import errors, services_flexibility
from solarline.engine import Engine
from tests.conftest import (
    make_ancillary_contract,
    make_balancing_action,
    make_curtailment_instruction,
    make_export_limit,
    make_flexibility_offer,
)


def test_comply_curtailment_by_peak_export(seeded_engine: Engine) -> None:
    make_curtailment_instruction(seeded_engine)
    seeded_engine.transition("curtailment_instruction", "cur1", "acknowledged", "boss")
    closed = services_flexibility.comply_curtailment(seeded_engine, "cur1", 1900000, "boss")
    assert closed["state"] == "complied"
    make_curtailment_instruction(seeded_engine, "cur2", instruction_ref="CUR-2027-082")
    seeded_engine.transition("curtailment_instruction", "cur2", "acknowledged", "boss")
    breached = services_flexibility.comply_curtailment(seeded_engine, "cur2", 2400000, "boss")
    assert breached["state"] == "breached"


def test_submit_offer_and_energy_arithmetic(seeded_engine: Engine) -> None:
    assert services_flexibility.offer_energy_wh(1500000, 120) == 3000000
    make_flexibility_offer(seeded_engine, capacity_w="0")
    with pytest.raises(errors.RefusalError) as caught:
        services_flexibility.submit_flexibility_offer(seeded_engine, "flex1", "boss")
    assert caught.value.code == "offer_incomplete"
    seeded_engine.update("flexibility_offer", "flex1", {"capacity_w": "1500000"}, "boss")
    submitted = services_flexibility.submit_flexibility_offer(seeded_engine, "flex1", "boss")
    assert submitted["state"] == "submitted"


def test_settle_balancing_inside_tolerance(seeded_engine: Engine) -> None:
    assert services_flexibility.delivery_bp(3000000, 2940000) == 9800
    make_balancing_action(seeded_engine, delivered_wh="2400000")
    seeded_engine.transition("balancing_action", "bal1", "delivered", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_flexibility.settle_balancing_action(seeded_engine, "bal1", "boss")
    assert caught.value.code == "delivery_outside_tolerance"
    make_balancing_action(seeded_engine, "bal2", action_on="2027-11-13")
    seeded_engine.transition("balancing_action", "bal2", "delivered", "boss")
    settled = services_flexibility.settle_balancing_action(seeded_engine, "bal2", "boss")
    assert settled["state"] == "settled"
    assert settled["settlement_cents"] == 42630


def test_activate_limit_and_ancillary(seeded_engine: Engine) -> None:
    make_export_limit(seeded_engine)
    assert services_flexibility.activate_export_limit(seeded_engine, "exp1", "boss")["state"] == (
        "active"
    )
    make_ancillary_contract(seeded_engine)
    active = services_flexibility.activate_ancillary_contract(seeded_engine, "anc1", "boss")
    assert active["state"] == "active"
    assert active["capacity_w"] == 1000000
