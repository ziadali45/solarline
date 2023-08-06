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
