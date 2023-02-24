"""Milestone, invoice and payment flow with exact totals."""

from solarline.engine import Engine
from solarline.finance_math import quote_total_cents
from tests.conftest import make_project, seed_site


def test_milestone_to_paid_invoice(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    engine.create(
        "milestone",
        "ms1",
        {
            "project_id": "pr1",
            "label": "Commissioning",
            "share_bp": "4000",
            "amount_cents": "4320.00",
            "due_on": "2027-02-12",
            "trigger": "commissioning",
        },
        "boss",
    )
    engine.transition("milestone", "ms1", "reached", "boss")
    total = quote_total_cents(432000, 0, 2000)
    engine.create(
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
    engine.transition("milestone", "ms1", "invoiced", "boss")
    engine.transition("invoice", "inv1", "issued", "boss")
    engine.create(
        "payment",
        "pay1",
        {
            "invoice_id": "inv1",
            "amount_cents": "5184.00",
            "received_on": "2027-02-20",
            "method": "bank_transfer",
        },
        "boss",
    )
    engine.transition("payment", "pay1", "cleared", "boss")
    assert engine.transition("invoice", "inv1", "paid", "boss")["total_cents"] == 518400
    assert engine.transition("milestone", "ms1", "paid", "boss")["state"] == "paid"
