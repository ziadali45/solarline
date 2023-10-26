"""Safety book aggregates at an as-of date."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create, make_ppe_item, make_training_record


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
    make_training_record(seeded_engine, "tr1", completed_on="2024-01-10", expires_on="2027-01-10")
    seeded_engine.transition("training_record", "tr1", "verified", "boss")
    make_ppe_item(seeded_engine, "ppe1")
    book = reports.safety_book(store, "2027-02-15")
    assert book["training_expiring_by"] == 1
    assert book["ppe_inspections_overdue"] == 1
    incidents = book["open_incidents"]
    assert isinstance(incidents, list) and incidents[0]["lost_days"] == 3


def test_safety_book_empty(seeded_engine: Engine, store: Store) -> None:
    book = reports.safety_book(store, "2027-02-15")
    assert book["open_incidents"] == []
    assert book["toolbox_talks_held"] == 0
