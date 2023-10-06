"""Crew and project books over seeded operations data."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create, make_project


def test_crew_book_load(seeded_engine: Engine, store: Store) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine,
        "crew",
        "crew-a",
        name="Alpha",
        lead_id="boss",
        size="4",
        specialism="roof",
    )
    create(
        seeded_engine,
        "assignment",
        "as1",
        project_id="pr1",
        crew_id="crew-a",
        starts_on="2027-02-01",
        ends_on="2027-02-05",
        role="install",
    )
    book = reports.crew_book(store, "2027-02-01")
    crews = book["crews"]
    assert isinstance(crews, list) and crews[0]["assignments"] == 1


def test_project_book_overdue(seeded_engine: Engine, store: Store) -> None:
    make_project(seeded_engine)
    book = reports.project_book(store, "2027-03-01")
    overdue = book["overdue_projects"]
    assert isinstance(overdue, list) and overdue[0]["id"] == "pr1"
    by_state = book["by_state"]
    assert isinstance(by_state, list) and by_state[0]["capacity_w"] == 10000


def test_ops_books_empty(seeded_engine: Engine, store: Store) -> None:
    assert reports.crew_book(store, "2027-02-01")["crews"] == []
    assert reports.project_book(store, "2027-02-01")["overdue_projects"] == []


def test_billing_book_receivables(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_invoice

    make_invoice(seeded_engine)
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    book = reports.billing_book(store, "2027-04-01")
    assert book["overdue_invoices"] == 1
    assert book["overdue_cents"] == 12000
    assert book["received_cents"] == 0


def test_metering_book_channels(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_meter_reading

    make_meter_reading(seeded_engine)
    book = reports.metering_book(store, "2027-03-31")
    channels = book["by_channel_quality"]
    assert isinstance(channels, list) and channels[0]["energy_wh"] == 42000


def test_quote_book_win_rate_unknown(seeded_engine: Engine, store: Store) -> None:
    book = reports.quote_book(store, "2027-02-01")
    assert book["win_rate_bp"] is None
    assert book["by_state"] == []


def test_stock_book_low_stock(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_spare_part, make_stock_movement

    make_spare_part(seeded_engine)
    make_stock_movement(seeded_engine)
    book = reports.stock_book(store)
    rows = book["parts"]
    assert isinstance(rows, list)


def test_asset_and_warranty_books_existing(seeded_engine: Engine, store: Store) -> None:
    assets = reports.asset_book(store)
    assert assets["assets"] == []
    warranties = reports.warranty_book(store, "2027-02-01")
    assert isinstance(warranties, dict)


def test_maintenance_due_book_window(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_maintenance_plan

    make_maintenance_plan(seeded_engine)
    book = reports.maintenance_due_book(store, "2027-08-15")
    due = book["due_within_30_days"]
    assert isinstance(due, list) and len(due) == 1
    assert book["overdue"] == []


def test_fault_age_book(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_fault_ticket

    make_fault_ticket(seeded_engine)
    book = reports.fault_age_book(store, "2027-03-01")
    rows = book["by_severity"]
    assert isinstance(rows, list) and rows[0]["open_faults"] == 1


def test_supplier_book_credit_use(seeded_engine: Engine, store: Store) -> None:
    from tests.test_procurement import make_supplier

    make_supplier(seeded_engine)
    seeded_engine.transition("supplier", "sup1", "approved", "boss")
    book = reports.supplier_book(store, "2027-02-01")
    rows = book["suppliers"]
    assert isinstance(rows, list) and rows[0]["credit_used_bp"] == 0


def test_contract_expiry_book(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    book = reports.contract_expiry_book(store, "2027-12-15")
    rows = book["expiring"]
    assert isinstance(rows, list) and len(rows) == 1
    assert int(book["fee_at_risk_cents"]) > 0


def test_training_book_expiring(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "training_record",
        "tr1",
        staff_id="boss",
        course="first_aid",
        completed_on="2026-03-01",
        expires_on="2027-03-01",
        provider="MedSafe",
        passed="true",
    )
    seeded_engine.transition("training_record", "tr1", "verified", "boss")
    book = reports.training_book(store, "2027-02-01")
    expiring = book["expiring"]
    assert isinstance(expiring, list) and expiring[0]["id"] == "tr1"


def test_incident_book_open_count(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "incident_report",
        "ir1",
        reported_by_id="boss",
        occurred_on="2027-02-03",
        kind="near_miss",
        severity="minor",
        summary="Dropped tool",
        lost_days="0",
    )
    book = reports.incident_book(store, "2027-02-15")
    assert book["open_incidents"] == 1


def test_alert_book_open_count(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_monitoring_alert

    make_monitoring_alert(seeded_engine, "al1", lost_yield_wh="42000")
    book = reports.alert_book(store, "2027-04-02")
    assert book["open_alerts"] == 1
    rows = book["by_kind_state"]
    assert isinstance(rows, list) and rows[0]["lost_yield_wh"] == 42000


def test_document_book_filed_count(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "document",
        "doc1",
        site_id="site1",
        kind="contract",
        title="Signed contract",
        storage_ref="files/doc1.pdf",
    )
    book = reports.document_book(store, "2027-02-01")
    assert book["filed"] == 1


def test_task_book_overdue(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_task

    make_task(seeded_engine)
    book = reports.task_book(store, "2027-03-01")
    assert book["overdue"] == 1


def test_permit_book_expiring(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "permit",
        "pm1",
        site_id="site1",
        kind="building",
        authority="City Council",
        fee_cents="250.00",
        expires_on="2027-04-01",
    )
    seeded_engine.transition("permit", "pm1", "submitted", "boss")
    seeded_engine.transition("permit", "pm1", "approved", "boss")
    book = reports.permit_book(store, "2027-02-01")
    assert book["expiring"] == 1


def test_customer_book_sites(seeded_engine: Engine, store: Store) -> None:
    book = reports.customer_book(store, "2027-02-01")
    assert book["sites"] == 1
    rows = book["by_kind_state"]
    assert isinstance(rows, list) and rows[0]["customers"] == 1


def test_staff_book_roles(seeded_engine: Engine, store: Store) -> None:
    book = reports.staff_book(store, "2027-02-01")
    rows = book["by_role_state"]
    assert isinstance(rows, list) and sum(int(r["staff"]) for r in rows) >= 1
    assert book["trained_staff"] == 0


def test_catalog_book_families(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_panel

    make_panel(seeded_engine)
    book = reports.catalog_book(store, "2027-02-01")
    families = book["families"]
    assert isinstance(families, dict)
    assert families["panels"]["models"] == 1
    assert families["batteries"]["models"] == 0


def test_survey_book_structures(seeded_engine: Engine, store: Store) -> None:
    book = reports.survey_book(store, "2027-02-01")
    rows = book["by_structure_state"]
    assert isinstance(rows, list)


def test_grid_book_empty(seeded_engine: Engine, store: Store) -> None:
    book = reports.grid_book(store, "2027-02-01")
    assert book["by_type_state"] == []


def test_rma_book_open_claims(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_warranty

    make_warranty(seeded_engine, "w1")
    create(
        seeded_engine,
        "rma",
        "rma1",
        warranty_id="w1",
        fault_summary="Dead string",
        raised_on="2027-03-01",
        claim_value_cents="120.00",
    )
    book = reports.rma_book(store, "2027-03-02")
    assert book["open_returns"] == 1
    assert book["open_claim_cents"] == 12000
