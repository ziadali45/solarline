"""Registry guards: entities, books, checks and commands agree."""

from solarline import checks, reports
from solarline.catalog import build_catalog
from solarline.cli_services import SERVICE_CALLS


def test_entity_names_unique() -> None:
    catalog = build_catalog()
    names = [entity.name for entity in catalog.entities()]
    assert len(names) == len(set(names))
    assert len(names) == 256


def test_every_entity_has_summary_fields() -> None:
    catalog = build_catalog()
    for entity in catalog.entities():
        assert entity.summary_fields, entity.name


def test_service_commands_unique_shape() -> None:
    for command, (callable_, fields) in SERVICE_CALLS.items():
        assert callable(callable_), command
        assert len(fields) == len(set(fields)), command


def test_books_and_checks_counts() -> None:
    assert len(reports.REPORTS) == 108
    assert len(checks.CHECKS) == 237
