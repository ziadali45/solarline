"""Relay operations book, checks and CLI assert outcomes."""

from solarline import reports, services_relayops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_battery_trip_test,
    make_event_record_review,
    make_relay_firmware_update,
    make_relay_injection_test,
    make_setting_audit_record,
)


def _seed_relayops(engine: Engine) -> None:
    make_relay_injection_test(engine, "r10relayops1")
    services_relayops.pass_relay_injection_test(engine, "r10relayops1", "boss")
    make_setting_audit_record(engine, "r10relayops2")
    services_relayops.review_setting_audit_record(engine, "r10relayops2", "boss")
    make_event_record_review(engine, "r10relayops3")
    services_relayops.accept_event_record_review(engine, "r10relayops3", "boss")
    make_battery_trip_test(engine, "r10relayops4")
    services_relayops.pass_battery_trip_test(engine, "r10relayops4", "boss")
    make_relay_firmware_update(engine, "r10relayops5")
    services_relayops.complete_relay_firmware_update(engine, "r10relayops5", "boss")


def test_relayops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_relayops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "relayops", "2027-12-31")
    assert book["relay_elements_tested"] == 42
    assert book["settings_checked"] == 128
    assert book["events_reviewed"] == 18
    assert book["trip_voltage_mv"] == 118000
    assert book["relay_update_cost_cents"] == 510000


def test_relayops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_relayops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_relay_failures_over",
            "reviewed_wrong_settings_over",
            "accepted_event_review_short",
            "passed_trip_voltage_low",
            "completed_relay_update_short",
        ),
    )
    store.execute("UPDATE relay_injection_test SET elements_failed = 58 WHERE id = 'r10relayops1'")
    assert "passed_relay_failures_over" in failing_checks(store)


def test_relayops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_relay_injection_test, "r10relayops1", "relay_injection_test"
    )
    assert_duplicate(
        seeded_engine, make_setting_audit_record, "r10relayops2", "setting_audit_record"
    )
    assert_duplicate(seeded_engine, make_event_record_review, "r10relayops3", "event_record_review")
    assert_duplicate(seeded_engine, make_battery_trip_test, "r10relayops4", "battery_trip_test")
    assert_duplicate(
        seeded_engine, make_relay_firmware_update, "r10relayops5", "relay_firmware_update"
    )


def test_relayops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "relayops",
        (
            "relay_injection_test",
            "setting_audit_record",
            "event_record_review",
            "battery_trip_test",
            "relay_firmware_update",
        ),
        (
            "relay_elements_tested",
            "settings_checked",
            "events_reviewed",
            "trip_voltage_mv",
            "relay_update_cost_cents",
        ),
    )
