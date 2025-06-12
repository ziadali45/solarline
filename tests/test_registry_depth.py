"""Registry depth: checks, reports and entities stay wired."""

from solarline import checks, reports
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store


def test_check_names_unique_and_described() -> None:
    names = [check.name for check in checks.CHECKS]
    assert len(names) == len(set(names))
    for check in checks.CHECKS:
        assert check.description.strip()
        assert "record_id" in check.sql


def test_report_names_unique_and_kebab() -> None:
    assert len(reports.REPORTS) == len(set(reports.REPORTS))
    for name in reports.REPORTS:
        assert name == name.lower()
        assert "_" not in name


def test_every_entity_has_states_and_seat() -> None:
    for entity in build_catalog().entities():
        assert len(entity.states) >= 2, entity.name
        assert entity.create_permission.endswith((".write", ".manage")), entity.name
        assert entity.fields, entity.name


def test_every_entity_table_exists(seeded_engine: Engine, store: Store) -> None:
    tables = {
        row["name"] for row in store.query("SELECT name FROM sqlite_master WHERE type = 'table'")
    }
    for entity in seeded_engine.catalog.entities():
        assert entity.name in tables, entity.name


def test_checks_run_on_empty_store(store: Store) -> None:
    result = checks.run_checks(store, "2027-06-01")
    assert len(result["checks"]) == len(checks.CHECKS)
    assert result["failures"] == sum(len(c["offenders"]) for c in result["checks"])
