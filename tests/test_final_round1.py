"""Round-1 surface: version, entities, reports, checks declared."""

from solarline import __version__, checks, reports
from solarline.catalog import build_catalog
from solarline.schema import latest_version


def test_version_and_schema() -> None:
    assert __version__ == "0.9.0"
    assert latest_version() == 123


def test_catalog_areas_present() -> None:
    names = {entity.name for entity in build_catalog().entities()}
    expected = {
        "staff",
        "customer",
        "site",
        "survey",
        "yield_estimate",
        "panel_model",
        "inverter_model",
        "battery_model",
        "quote",
        "permit",
        "grid_connection",
        "project",
        "crew",
        "commissioning_test",
        "telemetry_import",
        "meter_reading",
        "fault_ticket",
        "maintenance_plan",
        "warranty",
        "spare_part",
        "milestone",
        "invoice",
        "payment",
        "document",
        "task",
        "safety_permit",
        "installed_asset",
        "string_layout",
        "monitoring_alert",
    }
    assert expected <= names


def test_reports_and_checks_declared() -> None:
    assert len(reports.REPORTS) == 157
    assert len(checks.CHECKS) == 542
    assert len({check.name for check in checks.CHECKS}) == 542


def test_every_entity_has_lifecycle_and_seats() -> None:
    for entity in build_catalog().entities():
        assert entity.states
        assert entity.initial_state == entity.states[0]
        assert entity.create_permission.endswith((".write", ".manage"))
        assert entity.manage_permission.endswith(".manage")
        for state in entity.states:
            for target in entity.allowed_from(state):
                assert target in entity.states


def test_every_entity_fields_typed() -> None:
    kinds = {"text", "int", "cents", "bp", "date", "ref", "enum", "bool"}
    for entity in build_catalog().entities():
        assert entity.fields
        for field in entity.fields:
            assert field.kind in kinds
            if field.kind == "ref":
                assert field.ref
            if field.kind == "enum":
                assert field.choices


def test_summary_fields_are_declared() -> None:
    for entity in build_catalog().entities():
        declared = {field.name for field in entity.fields} | {"id", "state"}
        for name in entity.summary_fields:
            assert name in declared, (entity.name, name)
        for name in entity.readonly_fields:
            assert name in declared, (entity.name, name)
