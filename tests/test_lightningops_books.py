"""Lightning operations book, checks and CLI assert outcomes."""

from solarline import reports, services_lightningops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_air_terminal_audit,
    make_lightning_risk_review,
    make_strike_counter_reading,
    make_surge_device_check,
    make_surge_replacement,
)


def _seed_lightningops(engine: Engine) -> None:
    make_strike_counter_reading(engine, "r9lightningops1")
    services_lightningops.review_strike_counter_reading(engine, "r9lightningops1", "boss")
    make_surge_device_check(engine, "r9lightningops2")
    services_lightningops.verify_surge_device_check(engine, "r9lightningops2", "boss")
    make_air_terminal_audit(engine, "r9lightningops3")
    services_lightningops.pass_air_terminal_audit(engine, "r9lightningops3", "boss")
    make_surge_replacement(engine, "r9lightningops4")
    services_lightningops.complete_surge_replacement(engine, "r9lightningops4", "boss")
    make_lightning_risk_review(engine, "r9lightningops5")
    services_lightningops.accept_lightning_risk_review(engine, "r9lightningops5", "boss")


def test_lightningops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_lightningops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "lightningops", "2027-12-31")
    assert book["strikes"] == 2
    assert book["surge_devices_checked"] == 140
    assert book["terminals_checked"] == 36
    assert book["surge_replacement_cost_cents"] == 360000
    assert book["risk_reviews"] == 1


def test_lightningops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_lightningops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_strikes_over",
            "verified_surge_failures_over",
            "passed_terminal_damage_over",
            "completed_surge_replacement_short",
            "accepted_lightning_risk_over",
        ),
    )
    store.execute("UPDATE strike_counter_reading SET strikes = 9 WHERE id = 'r9lightningops1'")
    assert "reviewed_strikes_over" in failing_checks(store)


def test_lightningops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_strike_counter_reading, "r9lightningops1", "strike_counter_reading"
    )
    assert_duplicate(
        seeded_engine, make_surge_device_check, "r9lightningops2", "surge_device_check"
    )
    assert_duplicate(
        seeded_engine, make_air_terminal_audit, "r9lightningops3", "air_terminal_audit"
    )
    assert_duplicate(seeded_engine, make_surge_replacement, "r9lightningops4", "surge_replacement")
    assert_duplicate(
        seeded_engine, make_lightning_risk_review, "r9lightningops5", "lightning_risk_review"
    )


def test_lightningops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "lightningops",
        (
            "strike_counter_reading",
            "surge_device_check",
            "air_terminal_audit",
            "surge_replacement",
            "lightning_risk_review",
        ),
        (
            "strikes",
            "surge_devices_checked",
            "terminals_checked",
            "surge_replacement_cost_cents",
            "risk_reviews",
        ),
    )
