"""Roofing and mounting substrate book, checks and CLI assert outcomes."""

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
    make_membrane_inspection,
    make_penetration_detail,
    make_roof_condition_survey,
    make_roof_load_assessment,
)


def _seed_roofing(engine: Engine) -> None:
    make_roof_condition_survey(engine, "r8roofing1")
    engine.transition("roof_condition_survey", "r8roofing1", "surveyed", "boss")
    from solarline import services_roofing

    services_roofing.issue_roof_survey(engine, "r8roofing1", "boss")
    make_roof_load_assessment(engine, "r8roofing2")
    engine.transition("roof_load_assessment", "r8roofing2", "checked", "boss")
    from solarline import services_roofing

    services_roofing.approve_roof_load(engine, "r8roofing2", "boss")
    make_penetration_detail(engine, "r8roofing3")
    engine.transition("penetration_detail", "r8roofing3", "installed", "boss")
    from solarline import services_roofing

    services_roofing.seal_penetrations(engine, "r8roofing3", "boss")
    make_membrane_inspection(engine, "r8roofing4")
    engine.transition("membrane_inspection", "r8roofing4", "inspected", "boss")
    from solarline import services_roofing

    services_roofing.close_membrane_inspection(engine, "r8roofing4", "boss")


def test_roofing_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_roofing(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "roofing", "2027-12-31")
    assert book["roof_surveys_issued"] == 1
    assert book["roof_load_headroom_kg_m2"] == 31
    assert book["penetrations_sealed"] == 48
    assert book["membrane_inspections_closed"] == 1


def test_roofing_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_roofing(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "issued_roof_sound_short_life" not in failing
    assert "approved_roof_over_capacity" not in failing
    assert "sealed_penetrations_incomplete" not in failing
    assert "closed_membrane_seam_failures" not in failing
    store.execute(
        "UPDATE roof_condition_survey SET remaining_life_years = 8 WHERE id = 'r8roofing1'"
    )
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "issued_roof_sound_short_life" in failing


def test_roofing_duplicate_refused(seeded_engine: Engine) -> None:
    make_roof_condition_survey(seeded_engine, "r8roofing1")
    with pytest.raises(errors.RefusalError) as caught:
        make_roof_condition_survey(seeded_engine, "r8roofing1dup")
    assert caught.value.code == "duplicate_roof_condition_survey"
    make_roof_load_assessment(seeded_engine, "r8roofing2")
    with pytest.raises(errors.RefusalError) as caught:
        make_roof_load_assessment(seeded_engine, "r8roofing2dup")
    assert caught.value.code == "duplicate_roof_load_assessment"
    make_penetration_detail(seeded_engine, "r8roofing3")
    with pytest.raises(errors.RefusalError) as caught:
        make_penetration_detail(seeded_engine, "r8roofing3dup")
    assert caught.value.code == "duplicate_penetration_detail"
    make_membrane_inspection(seeded_engine, "r8roofing4")
    with pytest.raises(errors.RefusalError) as caught:
        make_membrane_inspection(seeded_engine, "r8roofing4dup")
    assert caught.value.code == "duplicate_membrane_inspection"


def test_roofing_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "roof_condition_survey", "r8roofing1")
    cli_seed_record(run_cli, "roof_load_assessment", "r8roofing2")
    cli_seed_record(run_cli, "penetration_detail", "r8roofing3")
    cli_seed_record(run_cli, "membrane_inspection", "r8roofing4")
    code, out, err = run_cli("--json", "report", "roofing", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "roof_surveys_issued" in book
    assert "roof_load_headroom_kg_m2" in book
    assert "penetrations_sealed" in book
    assert "membrane_inspections_closed" in book
