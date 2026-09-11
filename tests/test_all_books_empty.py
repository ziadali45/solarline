"""Every reporting book answers on an empty operational database."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store


def _assert_empty_figures(name: str, value: object) -> None:
    """No figure in an empty-database book may claim activity."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "export_price_cents_per_kwh":
                continue  # configured price echoed back, not activity
            _assert_empty_figures(name, item)
    elif isinstance(value, list):
        assert value == [], name
    elif isinstance(value, bool):
        raise AssertionError(f"{name} reports a boolean figure on an empty database")
    elif isinstance(value, int):
        assert value == 0, name
    else:
        assert value is None or isinstance(value, str), name


def test_every_book_runs_empty(seeded_engine: Engine, store: Store) -> None:
    for name in reports.REPORTS:
        book = reports.run_report(store, seeded_engine.catalog, name, "2027-06-01")
        assert isinstance(book, dict), name
        assert book, name


def test_every_book_reports_no_activity_unseeded(engine: Engine, store: Store) -> None:
    for name in reports.REPORTS:
        book = reports.run_report(store, engine.catalog, name, "2027-06-01")
        _assert_empty_figures(name, book)


def test_book_names_unique_and_sorted_shape() -> None:
    names = list(reports.REPORTS)
    assert len(names) == len(set(names))
    assert all(name == name.lower() for name in names)
    assert all("_" not in name for name in names)
