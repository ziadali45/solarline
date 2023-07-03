"""Milestone, invoice and payment flow with exact totals."""

from solarline.engine import Engine
from solarline.finance_math import quote_total_cents
from tests.conftest import create, make_project


def test_milestone_to_paid_invoice(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine,
        "milestone",
        "ms1",
        project_id="pr1",
        label="Commissioning",
        share_bp="4000",
        amount_cents="4320.00",
        due_on="2027-02-12",
        trigger="commissioning",
    )
    seeded_engine.transition("milestone", "ms1", "reached", "boss")
    total = quote_total_cents(432000, 0, 2000)
    seeded_engine.create(
        "invoice",
        "inv1",
        {
            "customer_id": "acme",
            "milestone_id": "ms1",
            "number": "INV-001",
            "subtotal_cents": "4320.00",
            "tax_bp": "2000",
            "total_cents": f"{total / 100:.2f}",
            "issued_on": "2027-02-12",
            "due_on": "2027-03-14",
        },
        "boss",
    )
    seeded_engine.transition("milestone", "ms1", "invoiced", "boss")
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    create(
        seeded_engine,
        "payment",
        "pay1",
        invoice_id="inv1",
        amount_cents="5184.00",
        received_on="2027-02-20",
        method="bank_transfer",
    )
    seeded_engine.transition("payment", "pay1", "cleared", "boss")
    assert seeded_engine.transition("invoice", "inv1", "paid", "boss")["total_cents"] == 518400
    assert seeded_engine.transition("milestone", "ms1", "paid", "boss")["state"] == "paid"
