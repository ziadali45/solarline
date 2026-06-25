"""IV curve operations book, checks and CLI assert outcomes."""

from solarline import reports, services_ivcurveops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bypass_diode_test,
    make_iv_curve_trace,
    make_module_flash_test_batch,
    make_string_current_comparison,
    make_tracer_calibration_record,
)


def _seed_ivcurveops(engine: Engine) -> None:
    make_iv_curve_trace(engine, "r10ivcurveops1")
    services_ivcurveops.pass_iv_curve_trace(engine, "r10ivcurveops1", "boss")
    make_string_current_comparison(engine, "r10ivcurveops2")
    services_ivcurveops.review_string_current_comparison(engine, "r10ivcurveops2", "boss")
    make_tracer_calibration_record(engine, "r10ivcurveops3")
    services_ivcurveops.pass_tracer_calibration_record(engine, "r10ivcurveops3", "boss")
    make_bypass_diode_test(engine, "r10ivcurveops4")
    services_ivcurveops.pass_bypass_diode_test(engine, "r10ivcurveops4", "boss")
    make_module_flash_test_batch(engine, "r10ivcurveops5")
    services_ivcurveops.complete_module_flash_test_batch(engine, "r10ivcurveops5", "boss")


def test_ivcurveops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_ivcurveops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "ivcurveops", "2027-12-31")
    assert book["strings_traced"] == 96
    assert book["string_deviation_bp"] == 280
    assert book["tracer_error_bp"] == 90
    assert book["diodes_tested"] == 144
    assert book["flash_test_cost_cents"] == 780000


def test_ivcurveops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_ivcurveops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_iv_failures_over",
            "reviewed_string_deviation_over",
            "passed_tracer_error_over",
            "passed_diode_failures_over",
            "completed_flash_below_over",
        ),
    )
    store.execute("UPDATE iv_curve_trace SET strings_failed = 130 WHERE id = 'r10ivcurveops1'")
    assert "passed_iv_failures_over" in failing_checks(store)


def test_ivcurveops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_iv_curve_trace, "r10ivcurveops1", "iv_curve_trace")
    assert_duplicate(
        seeded_engine, make_string_current_comparison, "r10ivcurveops2", "string_current_comparison"
    )
    assert_duplicate(
        seeded_engine, make_tracer_calibration_record, "r10ivcurveops3", "tracer_calibration_record"
    )
    assert_duplicate(seeded_engine, make_bypass_diode_test, "r10ivcurveops4", "bypass_diode_test")
    assert_duplicate(
        seeded_engine, make_module_flash_test_batch, "r10ivcurveops5", "module_flash_test_batch"
    )


def test_ivcurveops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "ivcurveops",
        (
            "iv_curve_trace",
            "string_current_comparison",
            "tracer_calibration_record",
            "bypass_diode_test",
            "module_flash_test_batch",
        ),
        (
            "strings_traced",
            "string_deviation_bp",
            "tracer_error_bp",
            "diodes_tested",
            "flash_test_cost_cents",
        ),
    )
