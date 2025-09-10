"""Logistics and freight workflow gates assert outcomes."""

from solarline import services_logistics
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_customs_entry,
    make_freight_invoice,
    make_route_survey,
    make_shipment_plan,
)


def test_book_shipment_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_shipment_plan,
        services_logistics.book_shipment,
        "shipment_plan",
        "r8logistics1bad",
        "r8logistics1",
        "shipment_over_capacity",
        "booked",
        path=(),
        bad={"pallet_count": "90"},
        good={"carrier": "FastFreight-2"},
    )


def test_clear_customs_entry_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_customs_entry,
        services_logistics.clear_customs_entry,
        "customs_entry",
        "r8logistics2bad",
        "r8logistics2",
        "duty_over_value",
        "cleared",
        path=(),
        bad={"duty_cents": "999000.00"},
        good={"entry_ref": "CUS-2027-01-2"},
    )


def test_approve_freight_invoice_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_freight_invoice,
        services_logistics.approve_freight_invoice,
        "freight_invoice",
        "r8logistics3bad",
        "r8logistics3",
        "freight_over_quote",
        "approved",
        path=("checked",),
        bad={"amount_cents": "20000.00"},
        good={"invoice_ref": "FR-1001-2"},
    )


def test_approve_route_survey_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_route_survey,
        services_logistics.approve_route_survey,
        "route_survey",
        "r8logistics4bad",
        "r8logistics4",
        "route_over_bridge_limit",
        "approved",
        path=("surveyed",),
        bad={"max_vehicle_kg": "40000"},
        good={"route_ref": "RTE-01-2"},
    )
