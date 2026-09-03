"""Stocktake operations book, checks and CLI assert outcomes."""

from solarline import reports, services_stocktakeops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bin_location_audit,
    make_cycle_count_record,
    make_obsolescence_check_record,
    make_stock_adjustment_record,
    make_variance_review_record,
)


def _seed_stocktakeops(engine: Engine) -> None:
    make_cycle_count_record(engine, "r10stocktakeops1")
    services_stocktakeops.complete_cycle_count_record(engine, "r10stocktakeops1", "boss")
    make_variance_review_record(engine, "r10stocktakeops2")
    services_stocktakeops.accept_variance_review_record(engine, "r10stocktakeops2", "boss")
    make_obsolescence_check_record(engine, "r10stocktakeops3")
    services_stocktakeops.verify_obsolescence_check_record(engine, "r10stocktakeops3", "boss")
    make_bin_location_audit(engine, "r10stocktakeops4")
    services_stocktakeops.review_bin_location_audit(engine, "r10stocktakeops4", "boss")
    make_stock_adjustment_record(engine, "r10stocktakeops5")
    services_stocktakeops.complete_stock_adjustment_record(engine, "r10stocktakeops5", "boss")


def test_stocktakeops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_stocktakeops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "stocktakeops", "2027-12-31")
    assert book["cycle_lines_counted"] == 320
    assert book["variance_units"] == 6
    assert book["stock_lines_checked"] == 210
    assert book["bins_checked"] == 180
    assert book["adjustment_value_cents"] == 290000


def test_stocktakeops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_stocktakeops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_cycle_count_short",
            "accepted_variance_over",
            "verified_obsolete_over",
            "reviewed_wrong_bins_over",
            "completed_adjustment_short",
        ),
    )
    store.execute("UPDATE cycle_count_record SET lines_counted = 140 WHERE id = 'r10stocktakeops1'")
    assert "completed_cycle_count_short" in failing_checks(store)


def test_stocktakeops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_cycle_count_record, "r10stocktakeops1", "cycle_count_record"
    )
    assert_duplicate(
        seeded_engine, make_variance_review_record, "r10stocktakeops2", "variance_review_record"
    )
    assert_duplicate(
        seeded_engine,
        make_obsolescence_check_record,
        "r10stocktakeops3",
        "obsolescence_check_record",
    )
    assert_duplicate(
        seeded_engine, make_bin_location_audit, "r10stocktakeops4", "bin_location_audit"
    )
    assert_duplicate(
        seeded_engine, make_stock_adjustment_record, "r10stocktakeops5", "stock_adjustment_record"
    )


def test_stocktakeops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "stocktakeops",
        (
            "cycle_count_record",
            "variance_review_record",
            "obsolescence_check_record",
            "bin_location_audit",
            "stock_adjustment_record",
        ),
        (
            "cycle_lines_counted",
            "variance_units",
            "stock_lines_checked",
            "bins_checked",
            "adjustment_value_cents",
        ),
    )
