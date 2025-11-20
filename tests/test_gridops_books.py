"""Grid operations book, checks and CLI assert outcomes."""

from solarline import reports, services_gridops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_metering_point,
    make_outage_notice,
    make_protection_setting,
    make_switching_order,
)


def _seed_gridops(engine: Engine) -> None:
    make_outage_notice(engine, "r8gridops1")
    services_gridops.acknowledge_outage(engine, "r8gridops1", "boss")
    make_switching_order(engine, "r8gridops2")
    services_gridops.approve_switching_order(engine, "r8gridops2", "boss")
    make_protection_setting(engine, "r8gridops3")
    services_gridops.apply_protection_setting(engine, "r8gridops3", "boss")
    make_metering_point(engine, "r8gridops4")
    services_gridops.register_metering_point(engine, "r8gridops4", "boss")


def test_gridops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_gridops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "gridops", "2027-12-31")
    assert book["outages_acknowledged"] == 1
    assert book["switching_orders_approved"] == 1
    assert book["protection_settings_applied"] == 1
    assert book["metering_capacity_kw"] == 4800


def test_gridops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_gridops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "acknowledged_outage_short_notice",
            "approved_switching_unchecked",
            "applied_protection_over_rating",
            "registered_metering_over_capacity",
        ),
    )
    store.execute("UPDATE outage_notice SET notice_days = 3 WHERE id = 'r8gridops1'")
    assert "acknowledged_outage_short_notice" in failing_checks(store)


def test_gridops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_outage_notice, "r8gridops1", "outage_notice")
    assert_duplicate(seeded_engine, make_switching_order, "r8gridops2", "switching_order")
    assert_duplicate(seeded_engine, make_protection_setting, "r8gridops3", "protection_setting")
    assert_duplicate(seeded_engine, make_metering_point, "r8gridops4", "metering_point")


def test_gridops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "gridops",
        ("outage_notice", "switching_order", "protection_setting", "metering_point"),
        (
            "outages_acknowledged",
            "switching_orders_approved",
            "protection_settings_applied",
            "metering_capacity_kw",
        ),
    )
