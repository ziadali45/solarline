"""Fault ticket and maintenance plan/visit flow."""

from solarline.engine import Engine
from tests.conftest import create


def test_fault_resolved_and_reopened(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "fault_ticket",
        "ft1",
        site_id="site1",
        category="inverter",
        severity="critical",
        summary="Inverter offline",
        reported_on="2027-04-01",
        due_on="2027-04-03",
        lost_yield_wh="84000",
    )
    for target in ("triaged", "in_progress", "resolved"):
        seeded_engine.transition("fault_ticket", "ft1", target, "boss")
    assert (
        seeded_engine.transition("fault_ticket", "ft1", "in_progress", "boss")["state"]
        == "in_progress"
    )
    seeded_engine.transition("fault_ticket", "ft1", "resolved", "boss")
    assert seeded_engine.transition("fault_ticket", "ft1", "closed", "boss")["state"] == "closed"


def test_maintenance_plan_and_visit(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "maintenance_plan",
        "mp1",
        site_id="site1",
        kind="cleaning",
        interval_days="180",
        next_due_on="2027-09-01",
        visit_price_cents="150.00",
    )
    create(seeded_engine, "maintenance_visit", "mv1", plan_id="mp1", scheduled_on="2027-09-01")
    seeded_engine.transition("maintenance_visit", "mv1", "missed", "boss")
    seeded_engine.transition("maintenance_visit", "mv1", "scheduled", "boss")
    row = seeded_engine.transition("maintenance_visit", "mv1", "done", "boss")
    assert row["state"] == "done"
