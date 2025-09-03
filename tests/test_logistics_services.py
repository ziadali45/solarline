"""Logistics and freight workflow gates assert outcomes."""

import pytest

from solarline import errors, services_logistics
from solarline.engine import Engine
from tests.conftest import (
    make_customs_entry,
    make_freight_invoice,
    make_route_survey,
    make_shipment_plan,
)


def test_book_shipment_gate(seeded_engine: Engine) -> None:
    make_shipment_plan(seeded_engine, "r8logistics1bad", pallet_count="90")
    with pytest.raises(errors.RefusalError) as caught:
        services_logistics.book_shipment(seeded_engine, "r8logistics1bad", "boss")
    assert caught.value.code == "shipment_over_capacity"
    make_shipment_plan(seeded_engine, "r8logistics1", carrier="FastFreight-2")
    done = services_logistics.book_shipment(seeded_engine, "r8logistics1", "boss")
    assert done["state"] == "booked"


def test_clear_customs_entry_gate(seeded_engine: Engine) -> None:
    make_customs_entry(seeded_engine, "r8logistics2bad", duty_cents="999000.00")
    with pytest.raises(errors.RefusalError) as caught:
        services_logistics.clear_customs_entry(seeded_engine, "r8logistics2bad", "boss")
    assert caught.value.code == "duty_over_value"
    make_customs_entry(seeded_engine, "r8logistics2", entry_ref="CUS-2027-01-2")
    done = services_logistics.clear_customs_entry(seeded_engine, "r8logistics2", "boss")
    assert done["state"] == "cleared"


def test_approve_freight_invoice_gate(seeded_engine: Engine) -> None:
    make_freight_invoice(seeded_engine, "r8logistics3bad", amount_cents="20000.00")
    seeded_engine.transition("freight_invoice", "r8logistics3bad", "checked", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_logistics.approve_freight_invoice(seeded_engine, "r8logistics3bad", "boss")
    assert caught.value.code == "freight_over_quote"
    make_freight_invoice(seeded_engine, "r8logistics3", invoice_ref="FR-1001-2")
    seeded_engine.transition("freight_invoice", "r8logistics3", "checked", "boss")
    done = services_logistics.approve_freight_invoice(seeded_engine, "r8logistics3", "boss")
    assert done["state"] == "approved"


def test_approve_route_survey_gate(seeded_engine: Engine) -> None:
    make_route_survey(seeded_engine, "r8logistics4bad", max_vehicle_kg="40000")
    seeded_engine.transition("route_survey", "r8logistics4bad", "surveyed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_logistics.approve_route_survey(seeded_engine, "r8logistics4bad", "boss")
    assert caught.value.code == "route_over_bridge_limit"
    make_route_survey(seeded_engine, "r8logistics4", route_ref="RTE-01-2")
    seeded_engine.transition("route_survey", "r8logistics4", "surveyed", "boss")
    done = services_logistics.approve_route_survey(seeded_engine, "r8logistics4", "boss")
    assert done["state"] == "approved"
