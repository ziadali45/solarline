"""Weather resilience book, checks and CLI assert outcomes."""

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
    make_hail_resistance_record,
    make_snow_load_assessment,
    make_storm_damage_inspection,
    make_wind_uplift_test,
)


def _seed_storm(engine: Engine) -> None:
    make_snow_load_assessment(engine, "r8storm1")
    from solarline import services_storm

    services_storm.issue_snow_assessment(engine, "r8storm1", "boss")
    make_wind_uplift_test(engine, "r8storm2")
    engine.transition("wind_uplift_test", "r8storm2", "performed", "boss")
    from solarline import services_storm

    services_storm.pass_wind_uplift(engine, "r8storm2", "boss")
    make_hail_resistance_record(engine, "r8storm3")
    from solarline import services_storm

    services_storm.verify_hail_resistance(engine, "r8storm3", "boss")
    make_storm_damage_inspection(engine, "r8storm4")
    engine.transition("storm_damage_inspection", "r8storm4", "inspected", "boss")
    from solarline import services_storm

    services_storm.clear_storm_damage(engine, "r8storm4", "boss")


def test_storm_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_storm(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "storm", "2027-12-31")
    assert book["snow_assessments_issued"] == 1
    assert book["wind_tests_passed"] == 1
    assert book["hail_records_verified"] == 1
    assert book["storm_inspections_cleared"] == 1


def test_storm_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_storm(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "issued_snow_over_rating" not in failing
    assert "passed_wind_uplift_failed" not in failing
    assert "verified_hail_failed" not in failing
    assert "cleared_storm_not_isolated" not in failing
    store.execute("UPDATE snow_load_assessment SET design_snow_kg_m2 = 100 WHERE id = 'r8storm1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "issued_snow_over_rating" in failing


def test_storm_duplicate_refused(seeded_engine: Engine) -> None:
    make_snow_load_assessment(seeded_engine, "r8storm1")
    with pytest.raises(errors.RefusalError) as caught:
        make_snow_load_assessment(seeded_engine, "r8storm1dup")
    assert caught.value.code == "duplicate_snow_load_assessment"
    make_wind_uplift_test(seeded_engine, "r8storm2")
    with pytest.raises(errors.RefusalError) as caught:
        make_wind_uplift_test(seeded_engine, "r8storm2dup")
    assert caught.value.code == "duplicate_wind_uplift_test"
    make_hail_resistance_record(seeded_engine, "r8storm3")
    with pytest.raises(errors.RefusalError) as caught:
        make_hail_resistance_record(seeded_engine, "r8storm3dup")
    assert caught.value.code == "duplicate_hail_resistance_record"
    make_storm_damage_inspection(seeded_engine, "r8storm4")
    with pytest.raises(errors.RefusalError) as caught:
        make_storm_damage_inspection(seeded_engine, "r8storm4dup")
    assert caught.value.code == "duplicate_storm_damage_inspection"


def test_storm_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "snow_load_assessment", "r8storm1")
    cli_seed_record(run_cli, "wind_uplift_test", "r8storm2")
    cli_seed_record(run_cli, "hail_resistance_record", "r8storm3")
    cli_seed_record(run_cli, "storm_damage_inspection", "r8storm4")
    code, out, err = run_cli("--json", "report", "storm", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "snow_assessments_issued" in book
    assert "wind_tests_passed" in book
    assert "hail_records_verified" in book
    assert "storm_inspections_cleared" in book
