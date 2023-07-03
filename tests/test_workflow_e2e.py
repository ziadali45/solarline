"""End to end: catalogue quote to project to paid invoice to O&M."""

from solarline import checks, reports, services, services_design
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create, make_inverter, make_panel, make_survey


def test_full_lifecycle(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    make_survey(engine)
    make_panel(engine)
    make_inverter(engine)
    quote = services_design.build_quote(
        engine,
        "q1",
        "acme",
        "site1",
        "p550",
        19,
        "inv10",
        None,
        592000,
        1000,
        2000,
        "2027-01-31",
        "boss",
    )
    assert quote["total_cents"] == 1080000
    engine.transition("quote", "q1", "sent", "boss")
    project = services.accept_quote_to_project(
        engine, "q1", "pr1", "boss", "2027-02-01", "2027-02-12", "boss"
    )
    assert project["budget_cents"] == 1080000
    milestones = services.generate_milestones(
        engine,
        "pr1",
        [
            ("Deposit", 3000, "2027-02-01", "signing"),
            ("Handover", 7000, "2027-02-12", "handover"),
        ],
        "boss",
    )
    assert sum(int(m["amount_cents"]) for m in milestones) == 1080000
    engine.transition("milestone", "pr1-ms1", "reached", "boss")
    invoice = services.invoice_milestone(
        engine,
        "pr1-ms1",
        "inv1",
        "INV-001",
        0,
        "2027-02-01",
        "2027-03-03",
        "boss",
    )
    assert invoice["total_cents"] == 324000
    settled = services.record_payment(
        engine, "inv1", "pay1", 324000, "2027-02-20", "bank_transfer", "boss"
    )
    assert settled["state"] in ("recorded", "cleared")
    assert engine.show("invoice", "inv1", "boss")["state"] == "paid"
    assert checks.run_checks(store, "2027-02-21")["failures"] == 0
    pipeline = reports.pipeline(store, build_catalog())
    assert pipeline["invoice"] == {"paid": 1}
    assert pipeline["quote"] == {"accepted": 1}


def test_operations_after_handover(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    create(
        engine,
        "maintenance_plan",
        "mp1",
        site_id="site1",
        kind="inspection",
        interval_days="365",
        next_due_on="2028-02-12",
        visit_price_cents="250.00",
    )
    visits = services.schedule_maintenance_visits(engine, "mp1", 1, "boss")
    assert visits[0]["scheduled_on"] == "2028-02-12"
    result = services_design.import_telemetry_csv(
        engine,
        "site1",
        "ti1",
        "date,energy_wh\n2027-03-01,42000\n2027-03-02,43000\n",
        "boss",
    )
    assert result["accepted"] == 2
    assert result["failures"] == []
    plan = engine.show("maintenance_plan", "mp1", "boss")
    assert plan["next_due_on"] == "2029-02-11"
