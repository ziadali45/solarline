"""Round-1 surface: version, entities, reports, checks declared."""

from solarline import __version__, checks, reports
from solarline.catalog import build_catalog
from solarline.schema import latest_version


def test_version_and_schema() -> None:
    assert __version__ == "0.1.0"
    assert latest_version() == 15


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
    assert len(reports.REPORTS) == 13
    assert len(checks.CHECKS) == 8
    assert len({check.name for check in checks.CHECKS}) == 8
