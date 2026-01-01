"""Grid code compliance book, checks and CLI assert outcomes."""

from solarline import reports, services_gridcode
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_frequency_response_test,
    make_harmonic_assessment,
    make_power_quality_measurement,
    make_voltage_dip_test,
)


def _seed_gridcode(engine: Engine) -> None:
    make_frequency_response_test(engine, "r8gridcode1")
    engine.transition("frequency_response_test", "r8gridcode1", "performed", "boss")
    services_gridcode.accept_frequency_response(engine, "r8gridcode1", "boss")
    make_voltage_dip_test(engine, "r8gridcode2")
    engine.transition("voltage_dip_test", "r8gridcode2", "performed", "boss")
    services_gridcode.accept_voltage_dip(engine, "r8gridcode2", "boss")
    make_power_quality_measurement(engine, "r8gridcode3")
    engine.transition("power_quality_measurement", "r8gridcode3", "analysed", "boss")
    services_gridcode.report_power_quality(engine, "r8gridcode3", "boss")
    make_harmonic_assessment(engine, "r8gridcode4")
    services_gridcode.issue_harmonic_assessment(engine, "r8gridcode4", "boss")


def test_gridcode_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_gridcode(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "gridcode", "2027-12-31")
    assert book["frequency_tests_accepted"] == 1
    assert book["voltage_dips_accepted"] == 1
    assert book["power_quality_pass_bp"] == 10000
    assert book["harmonic_assessments_issued"] == 1


def test_gridcode_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_gridcode(seeded_engine)
    assert_checks_clean(
        store,
        (
            "accepted_frequency_response_slow",
            "accepted_voltage_dip_tripped",
            "reported_power_quality_pass_outside_bands",
            "issued_harmonics_over_limit_unmitigated",
        ),
    )
    store.execute("UPDATE frequency_response_test SET response_ms = 400 WHERE id = 'r8gridcode1'")
    assert "accepted_frequency_response_slow" in failing_checks(store)


def test_gridcode_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_frequency_response_test, "r8gridcode1", "frequency_response_test"
    )
    assert_duplicate(seeded_engine, make_voltage_dip_test, "r8gridcode2", "voltage_dip_test")
    assert_duplicate(
        seeded_engine, make_power_quality_measurement, "r8gridcode3", "power_quality_measurement"
    )
    assert_duplicate(seeded_engine, make_harmonic_assessment, "r8gridcode4", "harmonic_assessment")


def test_gridcode_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "gridcode",
        (
            "frequency_response_test",
            "voltage_dip_test",
            "power_quality_measurement",
            "harmonic_assessment",
        ),
        (
            "frequency_tests_accepted",
            "voltage_dips_accepted",
            "power_quality_pass_bp",
            "harmonic_assessments_issued",
        ),
    )
