"""Safety book aggregates at an as-of date."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create


def test_safety_book_counts(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "incident_report",
        "ir1",
        site_id="site1",
        reported_by_id="boss",
        occurred_on="2027-02-03",
        kind="injury",
        severity="major",
        summary="Sprained ankle",
        lost_days="3",
    )
    create(
        seeded_engine,
        "training_record",
        "tr1",
        staff_id="boss",
        course="first_aid",
        completed_on="2024-01-10",
        expires_on="2027-01-10",
        provider="MedSafe",
        passed="true",
    )
    seeded_engine.transition("training_record", "tr1", "verified", "boss")
    create(
        seeded_engine,
        "ppe_item",
        "ppe1",
        staff_id="boss",
        kind="harness",
        issued_on="2026-07-15",
        inspection_due_on="2027-01-15",
        fit_checked="true",
    )
    book = reports.safety_book(store, "2027-02-15")
    assert book["training_expiring_by"] == 1
    assert book["ppe_inspections_overdue"] == 1
    incidents = book["open_incidents"]
    assert isinstance(incidents, list) and incidents[0]["lost_days"] == 3


def test_safety_book_empty(seeded_engine: Engine, store: Store) -> None:
    book = reports.safety_book(store, "2027-02-15")
    assert book["open_incidents"] == []
    assert book["toolbox_talks_held"] == 0
