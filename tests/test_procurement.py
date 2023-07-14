"""Procurement flow: supplier approval to verified receipt."""

import pytest

from solarline.engine import Engine
from solarline.errors import InputError, PermissionDeniedError
from tests.conftest import RunCli, bootstrap_cli, create


def make_supplier(engine: Engine) -> None:
    create(
        engine,
        "supplier",
        "sup1",
        name="Helios Direct",
        email="sales@helios.example",
        lead_time_days="21",
        on_time_bp="9400",
        category="modules",
        credit_limit_cents="50000.00",
    )


def make_order(engine: Engine) -> None:
    make_supplier(engine)
    create(
        engine,
        "purchase_order",
        "po1",
        supplier_id="sup1",
        number="PO-1001",
        ordered_on="2027-02-01",
        expected_on="2027-02-22",
        subtotal_cents="2280.00",
        freight_cents="90.00",
        total_cents="2370.00",
        terms="net_30",
    )


def test_supplier_approval_lifecycle(seeded_engine: Engine) -> None:
    make_supplier(seeded_engine)
    seeded_engine.transition("supplier", "sup1", "approved", "boss")
    row = seeded_engine.transition("supplier", "sup1", "preferred", "boss")
    assert row["state"] == "preferred"
    assert row["credit_limit_cents"] == 5000000


def test_purchase_order_receipt_flow(seeded_engine: Engine) -> None:
    make_order(seeded_engine)
    create(
        seeded_engine,
        "purchase_line",
        "pl1",
        order_id="po1",
        description="Panels",
        quantity="19",
        unit_price_cents="120.00",
        line_total_cents="2280.00",
    )
    seeded_engine.transition("purchase_order", "po1", "sent", "boss")
    seeded_engine.transition("purchase_order", "po1", "acknowledged", "boss")
    create(
        seeded_engine,
        "goods_receipt",
        "gr1",
        order_id="po1",
        received_on="2027-02-20",
        received_by_id="boss",
        units_received="19",
        units_rejected="0",
    )
    assert seeded_engine.transition("goods_receipt", "gr1", "verified", "boss")["state"]
    row = seeded_engine.transition("purchase_order", "po1", "received", "boss")
    assert row["total_cents"] == 237000


def test_procurement_refusals(seeded_engine: Engine) -> None:
    with pytest.raises(InputError):
        create(
            seeded_engine,
            "supplier",
            "supx",
            name="Bad",
            email="bad@example.com",
            lead_time_days="-1",
            on_time_bp="9000",
            category="modules",
            credit_limit_cents="0",
        )
    make_supplier(seeded_engine)
    with pytest.raises(InputError):
        create(
            seeded_engine,
            "purchase_order",
            "pox",
            supplier_id="sup1",
            number="PO-X",
            ordered_on="2027-02-01",
            expected_on="2027-02-22",
            subtotal_cents="1.00",
            freight_cents="0",
            total_cents="1.00",
            terms="net_90",
        )


def test_viewer_cannot_order(seeded_engine: Engine) -> None:
    make_supplier(seeded_engine)
    create(seeded_engine, "staff", "vic", full_name="Vic", role="viewer", email="vic@example.com")
    with pytest.raises(PermissionDeniedError):
        seeded_engine.create(
            "purchase_order",
            "pov",
            {
                "supplier_id": "sup1",
                "number": "PO-V",
                "ordered_on": "2027-02-01",
                "expected_on": "2027-02-22",
                "subtotal_cents": "1.00",
                "freight_cents": "0",
                "total_cents": "1.00",
                "terms": "prepaid",
            },
            "vic",
        )


def test_supplier_cli_round_trip(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, _ = run_cli(
        "supplier",
        "create",
        "sup1",
        "--name",
        "Helios",
        "--email",
        "s@helios.example",
        "--lead-time-days",
        "21",
        "--on-time-bp",
        "9400",
        "--category",
        "modules",
        "--credit-limit-cents",
        "50000.00",
    )
    assert code == 0
    assert "state=prospect" in out
