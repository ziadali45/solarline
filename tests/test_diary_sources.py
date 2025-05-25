"""Diary sources: every deadline query runs against the schema."""

from solarline import reports, reports_diary
from solarline.engine import Engine
from solarline.store import Store


def test_diary_sources_name_real_entities(seeded_engine: Engine) -> None:
    names = set(seeded_engine.catalog.names())
    for entity, _sql in reports_diary.DIARY_SOURCES:
        assert entity in names, entity


def test_diary_sources_are_bound_queries() -> None:
    for entity, sql in reports_diary.DIARY_SOURCES:
        assert sql.count("?") == 1, entity
        assert "due_on" in sql, entity
        assert "label" in sql, entity


def test_diary_book_runs_every_source(seeded_engine: Engine, store: Store) -> None:
    book = reports.run_report(store, seeded_engine.catalog, "diary", "2027-06-01")
    assert book["as_of"] == "2027-06-01"
    assert isinstance(book["items"], list)


def test_diary_sources_unique_per_entity() -> None:
    entities = [entity for entity, _sql in reports_diary.DIARY_SOURCES]
    assert len(entities) == len(set(entities))
