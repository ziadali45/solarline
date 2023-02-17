"""Fault ticket and maintenance plan/visit flow."""

from solarline.engine import Engine
from tests.conftest import make_admin, make_customer, make_site


def seeded(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    make_site(engine)


def test_fault_resolved_and_reopened(engine: Engine) -> None:
    seeded(engine)
    engine.create(
        "fault_ticket",
        "ft1",
        {
            "site_id": "site1",
            "category": "inverter",
            "severity": "critical",
            "summary": "Inverter offline",
            "reported_on": "2027-04-01",
            "due_on": "2027-04-03",
            "lost_yield_wh": "84000",
        },
        "boss",
    )
    for target in ("triaged", "in_progress", "resolved"):
        engine.transition("fault_ticket", "ft1", target, "boss")
    assert engine.transition("fault_ticket", "ft1", "in_progress", "boss")["state"] == "in_progress"
    engine.transition("fault_ticket", "ft1", "resolved", "boss")
    assert engine.transition("fault_ticket", "ft1", "closed", "boss")["state"] == "closed"


def test_maintenance_plan_and_visit(engine: Engine) -> None:
    seeded(engine)
    engine.create(
        "maintenance_plan",
        "mp1",
        {
            "site_id": "site1",
            "kind": "cleaning",
            "interval_days": "180",
            "next_due_on": "2027-09-01",
            "visit_price_cents": "150.00",
        },
        "boss",
    )
    engine.create(
        "maintenance_visit",
        "mv1",
        {"plan_id": "mp1", "scheduled_on": "2027-09-01"},
        "boss",
    )
    engine.transition("maintenance_visit", "mv1", "missed", "boss")
    engine.transition("maintenance_visit", "mv1", "scheduled", "boss")
    row = engine.transition("maintenance_visit", "mv1", "done", "boss")
    assert row["state"] == "done"
