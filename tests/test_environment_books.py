"""Environment book, checks, invariants and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_environment
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def _seed_environment(engine: Engine) -> None:
    makers.make_habitat_survey(engine)
    engine.transition("habitat_survey", "hab1", "in_progress", "boss")
    services_environment.issue_habitat_survey(engine, "hab1", "boss")
    makers.make_biodiversity_action(engine)
    engine.transition("biodiversity_action", "bio1", "in_progress", "boss")
    services_environment.complete_biodiversity(engine, "bio1", "2027-09-20", "boss")
    makers.make_noise_assessment(engine)
    services_environment.report_noise(engine, "noise1", "boss")
    makers.make_glare_assessment(engine)
    services_environment.report_glare(engine, "glare1", "boss")


def test_environment_book_delivery(seeded_engine: Engine, store: Store) -> None:
    _seed_environment(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "environment", "2027-10-15")
    assert book["habitats"][0]["species"] == 47
    assert book["biodiversity_completed_bp"] == 10_000
    assert book["biodiversity"][0]["delivered_area_m2"] == 8500
    assert book["overdue_actions"] == []
    assert book["noise_failed"] == 0
    assert book["glare_minutes_per_year"] == 35


def test_environment_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_environment(seeded_engine)
    store.execute("UPDATE noise_assessment SET measured_db_x10 = 450 WHERE id = 'noise1'")
    result = checks.run_checks(store, "2027-10-15")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "noise_verdict_against_limit" in failing


def test_environment_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_habitat_survey(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_habitat_survey(seeded_engine, "hab2")
    assert caught.value.code == "duplicate_habitat_survey"
    makers.make_biodiversity_action(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_biodiversity_action(seeded_engine, "bio2")
    assert caught.value.code == "duplicate_biodiversity_action"


def test_environment_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "biodiversity_action", "bio1")
    assert code == 0, err
    code, out, err = run_cli("--json", "flag-overdue-biodiversity", "--as-of", "2027-11-01")
    assert code == 0, err
    assert json.loads(out)["flagged"] == ["bio1"]
    code, out, err = run_cli("--json", "report", "environment", "--as-of", "2027-11-01")
    assert code == 0, err
    assert [row["id"] for row in json.loads(out)["overdue_actions"]] == ["bio1"]
