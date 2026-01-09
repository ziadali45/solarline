"""Thermal operations book, checks and CLI assert outcomes."""

from solarline import reports, services_thermalops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_cooling_check,
    make_heat_derating_review,
    make_junction_box_inspection,
    make_thermal_remediation,
    make_thermal_scan,
)


def _seed_thermalops(engine: Engine) -> None:
    make_thermal_scan(engine, "r9thermalops1")
    services_thermalops.review_thermal_scan(engine, "r9thermalops1", "boss")
    make_cooling_check(engine, "r9thermalops2")
    services_thermalops.verify_cooling_check(engine, "r9thermalops2", "boss")
    make_heat_derating_review(engine, "r9thermalops3")
    services_thermalops.accept_heat_derating_review(engine, "r9thermalops3", "boss")
    make_junction_box_inspection(engine, "r9thermalops4")
    services_thermalops.pass_junction_box_inspection(engine, "r9thermalops4", "boss")
    make_thermal_remediation(engine, "r9thermalops5")
    services_thermalops.verify_thermal_remediation(engine, "r9thermalops5", "boss")


def test_thermalops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_thermalops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "thermalops", "2027-12-31")
    assert book["thermal_hotspots"] == 3
    assert book["cooling_checks"] == 1
    assert book["derating_bp"] == 640
    assert book["junction_boxes_checked"] == 240
    assert book["remediation_cost_cents"] == 450000


def test_thermalops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_thermalops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_thermal_hotspots_over",
            "verified_cooling_airflow_low",
            "accepted_derating_over",
            "passed_junction_failures_over",
            "verified_remediation_incomplete",
        ),
    )
    store.execute("UPDATE thermal_scan SET hotspots = 9 WHERE id = 'r9thermalops1'")
    assert "reviewed_thermal_hotspots_over" in failing_checks(store)


def test_thermalops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_thermal_scan, "r9thermalops1", "thermal_scan")
    assert_duplicate(seeded_engine, make_cooling_check, "r9thermalops2", "cooling_check")
    assert_duplicate(
        seeded_engine, make_heat_derating_review, "r9thermalops3", "heat_derating_review"
    )
    assert_duplicate(
        seeded_engine, make_junction_box_inspection, "r9thermalops4", "junction_box_inspection"
    )
    assert_duplicate(
        seeded_engine, make_thermal_remediation, "r9thermalops5", "thermal_remediation"
    )


def test_thermalops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "thermalops",
        (
            "thermal_scan",
            "cooling_check",
            "heat_derating_review",
            "junction_box_inspection",
            "thermal_remediation",
        ),
        (
            "thermal_hotspots",
            "cooling_checks",
            "derating_bp",
            "junction_boxes_checked",
            "remediation_cost_cents",
        ),
    )
