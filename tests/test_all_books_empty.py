"""Every reporting book answers on an empty operational database."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store


def test_every_book_runs_empty(seeded_engine: Engine, store: Store) -> None:
    for name in reports.REPORTS:
        book = reports.run_report(store, seeded_engine.catalog, name, "2027-06-01")
        assert isinstance(book, dict), name
        assert book, name


def test_book_names_unique_and_sorted_shape() -> None:
    names = list(reports.REPORTS)
    assert len(names) == len(set(names))
    assert all(name == name.lower() for name in names)
    assert all("_" not in name for name in names)
