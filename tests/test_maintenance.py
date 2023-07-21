"""Fault ticket and maintenance plan/visit flow."""

from solarline.engine import Engine
from tests.conftest import create, make_fault_ticket, make_maintenance_plan


def test_fault_resolved_and_reopened(seeded_engine: Engine) -> None:
    make_fault_ticket(
        seeded_engine, "ft1", severity="critical", summary="Inverter offline", lost_yield_wh="84000"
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
    make_maintenance_plan(seeded_engine, "mp1")
    create(seeded_engine, "maintenance_visit", "mv1", plan_id="mp1", scheduled_on="2027-09-01")
    seeded_engine.transition("maintenance_visit", "mv1", "missed", "boss")
    seeded_engine.transition("maintenance_visit", "mv1", "scheduled", "boss")
    row = seeded_engine.transition("maintenance_visit", "mv1", "done", "boss")
    assert row["state"] == "done"
