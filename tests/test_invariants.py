"""Cross-record invariants refuse impossible operational states."""

import pytest

from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import make_project, seed_site


def test_safety_permit_needs_risk_assessment(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    engine.create(
        "safety_permit",
        "sp1",
        {
            "project_id": "pr1",
            "kind": "electrical_isolation",
            "issued_by_id": "boss",
            "valid_from": "2027-02-01",
            "valid_until": "2027-02-12",
            "risk_assessment_done": "false",
        },
        "boss",
    )
    with pytest.raises(RefusalError) as caught:
        engine.transition("safety_permit", "sp1", "active", "boss")
    assert caught.value.code == "risk_assessment_missing"


def test_stock_cannot_go_negative(engine: Engine) -> None:
    seed_site(engine)
    engine.create(
        "spare_part",
        "mc4",
        {
            "sku": "MC4-SET",
            "description": "MC4 pair",
            "category": "connector",
            "reorder_level": "5",
            "unit_cost_cents": "3.50",
        },
        "boss",
    )
    with pytest.raises(RefusalError) as caught:
        engine.create(
            "stock_movement",
            "sm1",
            {
                "part_id": "mc4",
                "kind": "issue",
                "quantity_delta": "-1",
                "moved_on": "2027-04-02",
            },
            "boss",
        )
    assert caught.value.code == "stock_negative"


def test_crew_double_booking_refused(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    engine.create(
        "crew",
        "crew-a",
        {"name": "Alpha", "lead_id": "boss", "size": "4", "specialism": "roof"},
        "boss",
    )
    payload = {
        "project_id": "pr1",
        "crew_id": "crew-a",
        "starts_on": "2027-02-01",
        "ends_on": "2027-02-05",
        "role": "install",
    }
    engine.create("assignment", "as1", payload, "boss")
    with pytest.raises(RefusalError) as caught:
        engine.create("assignment", "as2", payload, "boss")
    assert caught.value.code == "crew_double_booked"


def test_milestone_shares_capped(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    base = {
        "project_id": "pr1",
        "label": "Stage",
        "amount_cents": "100.00",
        "due_on": "2027-02-12",
        "trigger": "signing",
    }
    engine.create("milestone", "ms1", {**base, "share_bp": "7000"}, "boss")
    with pytest.raises(RefusalError) as caught:
        engine.create("milestone", "ms2", {**base, "share_bp": "4000"}, "boss")
    assert caught.value.code == "milestone_shares_exceed"


def test_invoice_paid_needs_cleared_cover(engine: Engine) -> None:
    seed_site(engine)
    engine.create(
        "invoice",
        "inv1",
        {
            "customer_id": "acme",
            "number": "INV-001",
            "subtotal_cents": "100.00",
            "tax_bp": "0",
            "total_cents": "100.00",
            "issued_on": "2027-02-12",
            "due_on": "2027-03-14",
        },
        "boss",
    )
    engine.transition("invoice", "inv1", "issued", "boss")
    with pytest.raises(RefusalError) as caught:
        engine.transition("invoice", "inv1", "paid", "boss")
    assert caught.value.code == "invoice_unpaid"


def test_handover_needs_passed_tests(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    for target in ("scheduled", "installing", "commissioning"):
        engine.transition("project", "pr1", target, "boss")
    with pytest.raises(RefusalError) as caught:
        engine.transition("project", "pr1", "handover", "boss")
    assert caught.value.code == "commissioning_incomplete"
