"""Service guards refuse typed, with stable codes, leaving no partials."""

import pytest

from solarline import services, services_design
from solarline.engine import Engine
from solarline.errors import NotFoundError, RefusalError
from tests.conftest import create, make_project, make_quote


def test_accept_quote_requires_sent(seeded_engine: Engine) -> None:
    make_quote(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services.accept_quote_to_project(
            seeded_engine,
            "q1",
            "pr1",
            "boss",
            "2027-02-01",
            "2027-02-12",
            "boss",
        )
    assert caught.value.code == "quote_not_sent"
    assert seeded_engine.list("project", "boss") == []


def test_accept_missing_quote(seeded_engine: Engine) -> None:
    with pytest.raises(NotFoundError):
        services.accept_quote_to_project(
            seeded_engine,
            "nope",
            "pr1",
            "boss",
            "2027-02-01",
            "2027-02-12",
            "boss",
        )


def test_milestone_shares_must_sum_whole(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services.generate_milestones(
            seeded_engine,
            "pr1",
            [("Deposit", 5000, "2027-02-01", "signing")],
            "boss",
        )
    assert caught.value.code == "milestone_shares_exceed"
    assert seeded_engine.list("milestone", "boss") == []


def test_milestones_sum_to_budget_exactly(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    rows = services.generate_milestones(
        seeded_engine,
        "pr1",
        [
            ("Deposit", 3333, "2027-02-01", "signing"),
            ("Install", 3333, "2027-02-05", "install_start"),
            ("Handover", 3334, "2027-02-12", "handover"),
        ],
        "boss",
    )
    budget = seeded_engine.show("project", "pr1", "boss")["budget_cents"]
    assert sum(int(row["amount_cents"]) for row in rows) == budget


def test_schedule_visits_bounds(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "maintenance_plan",
        "mp1",
        site_id="site1",
        kind="cleaning",
        interval_days="180",
        next_due_on="2027-08-01",
        visit_price_cents="150.00",
    )
    for bad in (0, 25):
        with pytest.raises(RefusalError):
            services.schedule_maintenance_visits(seeded_engine, "mp1", bad, "boss")
    rows = services.schedule_maintenance_visits(seeded_engine, "mp1", 2, "boss")
    assert len(rows) == 2
    plan = seeded_engine.show("maintenance_plan", "mp1", "boss")
    assert plan["next_due_on"] > "2027-08-01"


def test_build_quote_refuses_bad_inputs(seeded_engine: Engine) -> None:
    with pytest.raises(RefusalError):
        services_design.build_quote(
            seeded_engine,
            "q1",
            "acme",
            "site1",
            "p550",
            0,
            "inv10",
            None,
            0,
            0,
            0,
            "2027-01-31",
            "boss",
        )
    with pytest.raises(NotFoundError):
        services_design.build_quote(
            seeded_engine,
            "q1",
            "acme",
            "site1",
            "nope",
            10,
            "inv10",
            None,
            0,
            0,
            0,
            "2027-01-31",
            "boss",
        )
