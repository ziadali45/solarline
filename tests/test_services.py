"""Domain service workflows and their refusals."""

import pytest

from solarline import services
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import make_project, make_quote, seed_site


def test_accept_quote_opens_project(engine: Engine) -> None:
    seed_site(engine)
    make_quote(engine)
    with pytest.raises(RefusalError):
        services.accept_quote_to_project(
            engine, "q1", "pr1", "boss", "2027-02-01", "2027-02-12", "boss"
        )
    engine.transition("quote", "q1", "sent", "boss")
    project = services.accept_quote_to_project(
        engine, "q1", "pr1", "boss", "2027-02-01", "2027-02-12", "boss"
    )
    assert project["capacity_w"] == 10000
    assert project["budget_cents"] == 1080000
    assert engine.show("quote", "q1", "boss")["state"] == "accepted"


def test_generate_milestones_sums_to_budget(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    created = services.generate_milestones(
        engine,
        "pr1",
        [
            ("Signing", 3000, "2027-02-01", "signing"),
            ("Delivery", 4000, "2027-02-05", "delivery"),
            ("Handover", 3000, "2027-02-12", "handover"),
        ],
        "boss",
    )
    assert sum(int(row["amount_cents"]) for row in created) == 900000
    with pytest.raises(RefusalError):
        services.generate_milestones(
            engine, "pr1", [("Only", 5000, "2027-02-01", "signing")], "boss"
        )


def test_schedule_visits_advances_due_date(engine: Engine) -> None:
    seed_site(engine)
    engine.create(
        "maintenance_plan",
        "mp1",
        {
            "site_id": "site1",
            "kind": "cleaning",
            "interval_days": "180",
            "next_due_on": "2027-03-01",
            "visit_price_cents": "150.00",
        },
        "boss",
    )
    visits = services.schedule_maintenance_visits(engine, "mp1", 3, "boss")
    assert [row["scheduled_on"] for row in visits] == [
        "2027-03-01",
        "2027-08-28",
        "2028-02-24",
    ]
    plan = engine.show("maintenance_plan", "mp1", "boss")
    assert plan["next_due_on"] == "2028-08-22"


def test_raise_fault_from_alert(engine: Engine) -> None:
    seed_site(engine)
    engine.create(
        "monitoring_alert",
        "al1",
        {
            "site_id": "site1",
            "kind": "offline",
            "raised_on": "2027-04-01",
            "lost_yield_wh": "42000",
        },
        "boss",
    )
    ticket = services.raise_fault_from_alert(engine, "al1", "ft1", "2027-04-03", "boss")
    assert ticket["category"] == "monitoring"
    alert = engine.show("monitoring_alert", "al1", "boss")
    assert alert["fault_ticket_id"] == "ft1"
    assert alert["state"] == "acknowledged"
