"""Hail operations book, checks and CLI assert outcomes."""

from solarline import reports, services_hailops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_cracked_module_swap,
    make_glass_integrity_check,
    make_hail_assessment,
    make_hail_protection_review,
    make_hail_sensor_check,
)


def _seed_hailops(engine: Engine) -> None:
    make_hail_assessment(engine, "r9hailops1")
    services_hailops.review_hail_assessment(engine, "r9hailops1", "boss")
    make_glass_integrity_check(engine, "r9hailops2")
    services_hailops.verify_glass_integrity_check(engine, "r9hailops2", "boss")
    make_hail_protection_review(engine, "r9hailops3")
    services_hailops.accept_hail_protection_review(engine, "r9hailops3", "boss")
    make_cracked_module_swap(engine, "r9hailops4")
    services_hailops.complete_cracked_module_swap(engine, "r9hailops4", "boss")
    make_hail_sensor_check(engine, "r9hailops5")
    services_hailops.verify_hail_sensor_check(engine, "r9hailops5", "boss")


def test_hailops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_hailops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "hailops", "2027-12-31")
    assert book["modules_checked"] == 900
    assert book["panels_tested"] == 240
    assert book["hail_reviews"] == 1
    assert book["module_swap_cost_cents"] == 1240000
    assert book["hail_hail_sensors_checked"] == 8


def test_hailops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_hailops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_hail_cracks_over",
            "verified_glass_failures_over",
            "accepted_hail_cover_short",
            "completed_module_swap_short",
            "verified_hail_sensor_faults_over",
        ),
    )
    store.execute("UPDATE hail_assessment SET modules_cracked = 1100 WHERE id = 'r9hailops1'")
    assert "reviewed_hail_cracks_over" in failing_checks(store)


def test_hailops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_hail_assessment, "r9hailops1", "hail_assessment")
    assert_duplicate(
        seeded_engine, make_glass_integrity_check, "r9hailops2", "glass_integrity_check"
    )
    assert_duplicate(
        seeded_engine, make_hail_protection_review, "r9hailops3", "hail_protection_review"
    )
    assert_duplicate(seeded_engine, make_cracked_module_swap, "r9hailops4", "cracked_module_swap")
    assert_duplicate(seeded_engine, make_hail_sensor_check, "r9hailops5", "hail_sensor_check")


def test_hailops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "hailops",
        (
            "hail_assessment",
            "glass_integrity_check",
            "hail_protection_review",
            "cracked_module_swap",
            "hail_sensor_check",
        ),
        (
            "modules_checked",
            "panels_tested",
            "hail_reviews",
            "module_swap_cost_cents",
            "hail_hail_sensors_checked",
        ),
    )
