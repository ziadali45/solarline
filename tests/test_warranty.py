"""Warranty claim and RMA replacement flow."""

from solarline.engine import Engine
from tests.conftest import make_admin, make_customer, make_site


def test_rma_replacement_flow(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    make_site(engine)
    engine.create(
        "warranty",
        "w1",
        {
            "site_id": "site1",
            "component": "inverter",
            "manufacturer": "Voltwerk",
            "serial_number": "VW-123",
            "starts_on": "2027-02-12",
            "expires_on": "2037-02-12",
            "cover_limit_cents": "1800.00",
        },
        "boss",
    )
    engine.transition("warranty", "w1", "claim_open", "boss")
    engine.create(
        "rma",
        "rma1",
        {
            "warranty_id": "w1",
            "fault_summary": "MPPT failure",
            "raised_on": "2027-04-01",
            "claim_value_cents": "1800.00",
        },
        "boss",
    )
    for target in ("approved", "shipped", "replaced", "closed"):
        row = engine.transition("rma", "rma1", target, "boss")
    assert row["state"] == "closed"
    assert engine.transition("warranty", "w1", "active", "boss")["state"] == "active"
