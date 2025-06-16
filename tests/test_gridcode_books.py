"""Grid code compliance book, checks and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_frequency_response_test,
    make_harmonic_assessment,
    make_power_quality_measurement,
    make_voltage_dip_test,
)


def _seed_gridcode(engine: Engine) -> None:
    make_frequency_response_test(engine, "r8gridcode1")
    engine.transition("frequency_response_test", "r8gridcode1", "performed", "boss")
    from solarline import services_gridcode

    services_gridcode.accept_frequency_response(engine, "r8gridcode1", "boss")
    make_voltage_dip_test(engine, "r8gridcode2")
    engine.transition("voltage_dip_test", "r8gridcode2", "performed", "boss")
    from solarline import services_gridcode

    services_gridcode.accept_voltage_dip(engine, "r8gridcode2", "boss")
    make_power_quality_measurement(engine, "r8gridcode3")
    engine.transition("power_quality_measurement", "r8gridcode3", "analysed", "boss")
    from solarline import services_gridcode

    services_gridcode.report_power_quality(engine, "r8gridcode3", "boss")
    make_harmonic_assessment(engine, "r8gridcode4")
    from solarline import services_gridcode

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
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "accepted_frequency_response_slow" not in failing
    assert "accepted_voltage_dip_tripped" not in failing
    assert "reported_power_quality_pass_outside_bands" not in failing
    assert "issued_harmonics_over_limit_unmitigated" not in failing
    store.execute("UPDATE frequency_response_test SET response_ms = 400 WHERE id = 'r8gridcode1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "accepted_frequency_response_slow" in failing


def test_gridcode_duplicate_refused(seeded_engine: Engine) -> None:
    make_frequency_response_test(seeded_engine, "r8gridcode1")
    with pytest.raises(errors.RefusalError) as caught:
        make_frequency_response_test(seeded_engine, "r8gridcode1dup")
    assert caught.value.code == "duplicate_frequency_response_test"
    make_voltage_dip_test(seeded_engine, "r8gridcode2")
    with pytest.raises(errors.RefusalError) as caught:
        make_voltage_dip_test(seeded_engine, "r8gridcode2dup")
    assert caught.value.code == "duplicate_voltage_dip_test"
    make_power_quality_measurement(seeded_engine, "r8gridcode3")
    with pytest.raises(errors.RefusalError) as caught:
        make_power_quality_measurement(seeded_engine, "r8gridcode3dup")
    assert caught.value.code == "duplicate_power_quality_measurement"
    make_harmonic_assessment(seeded_engine, "r8gridcode4")
    with pytest.raises(errors.RefusalError) as caught:
        make_harmonic_assessment(seeded_engine, "r8gridcode4dup")
    assert caught.value.code == "duplicate_harmonic_assessment"


def test_gridcode_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "frequency_response_test", "r8gridcode1")
    cli_seed_record(run_cli, "voltage_dip_test", "r8gridcode2")
    cli_seed_record(run_cli, "power_quality_measurement", "r8gridcode3")
    cli_seed_record(run_cli, "harmonic_assessment", "r8gridcode4")
    code, out, err = run_cli("--json", "report", "gridcode", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "frequency_tests_accepted" in book
    assert "voltage_dips_accepted" in book
    assert "power_quality_pass_bp" in book
    assert "harmonic_assessments_issued" in book
