"""Training academy book, checks and CLI assert outcomes."""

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
    make_apprenticeship_record,
    make_certification_renewal,
    make_competency_assessment,
    make_safety_drill,
)


def _seed_academy(engine: Engine) -> None:
    make_competency_assessment(engine, "r8academy1")
    engine.transition("competency_assessment", "r8academy1", "assessed", "boss")
    from solarline import services_academy

    services_academy.pass_competency(engine, "r8academy1", "boss")
    make_apprenticeship_record(engine, "r8academy2")
    engine.transition("apprenticeship_record", "r8academy2", "in_progress", "boss")
    from solarline import services_academy

    services_academy.complete_apprenticeship(engine, "r8academy2", "boss")
    make_certification_renewal(engine, "r8academy3")
    from solarline import services_academy

    services_academy.renew_certification(engine, "r8academy3", "boss")
    make_safety_drill(engine, "r8academy4")
    engine.transition("safety_drill", "r8academy4", "performed", "boss")
    from solarline import services_academy

    services_academy.close_safety_drill(engine, "r8academy4", "boss")


def test_academy_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_academy(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "academy", "2027-12-31")
    assert book["competencies_passed"] == 1
    assert book["apprenticeships_completed"] == 1
    assert book["certifications_renewed"] == 1
    assert book["drills_closed"] == 1


def test_academy_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_academy(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "passed_competency_below_pass" not in failing
    assert "completed_apprenticeship_hours_short" not in failing
    assert "renewed_certification_not_extended" not in failing
    assert "closed_drill_over_limit" not in failing
    store.execute("UPDATE competency_assessment SET score_bp = 5000 WHERE id = 'r8academy1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "passed_competency_below_pass" in failing


def test_academy_duplicate_refused(seeded_engine: Engine) -> None:
    make_competency_assessment(seeded_engine, "r8academy1")
    with pytest.raises(errors.RefusalError) as caught:
        make_competency_assessment(seeded_engine, "r8academy1dup")
    assert caught.value.code == "duplicate_competency_assessment"
    make_apprenticeship_record(seeded_engine, "r8academy2")
    with pytest.raises(errors.RefusalError) as caught:
        make_apprenticeship_record(seeded_engine, "r8academy2dup")
    assert caught.value.code == "duplicate_apprenticeship_record"
    make_certification_renewal(seeded_engine, "r8academy3")
    with pytest.raises(errors.RefusalError) as caught:
        make_certification_renewal(seeded_engine, "r8academy3dup")
    assert caught.value.code == "duplicate_certification_renewal"
    make_safety_drill(seeded_engine, "r8academy4")
    with pytest.raises(errors.RefusalError) as caught:
        make_safety_drill(seeded_engine, "r8academy4dup")
    assert caught.value.code == "duplicate_safety_drill"


def test_academy_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "competency_assessment", "r8academy1")
    cli_seed_record(run_cli, "apprenticeship_record", "r8academy2")
    cli_seed_record(run_cli, "certification_renewal", "r8academy3")
    cli_seed_record(run_cli, "safety_drill", "r8academy4")
    code, out, err = run_cli("--json", "report", "academy", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "competencies_passed" in book
    assert "apprenticeships_completed" in book
    assert "certifications_renewed" in book
    assert "drills_closed" in book
