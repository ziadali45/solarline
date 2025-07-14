"""Customer care book, checks and CLI assert outcomes."""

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
    make_complaint_case,
    make_escalation_record,
    make_satisfaction_survey,
    make_service_credit_note,
)


def _seed_care(engine: Engine) -> None:
    make_complaint_case(engine, "r8care1")
    engine.transition("complaint_case", "r8care1", "investigating", "boss")
    from solarline import services_care

    services_care.resolve_complaint(engine, "r8care1", "boss")
    make_satisfaction_survey(engine, "r8care2")
    engine.transition("satisfaction_survey", "r8care2", "answered", "boss")
    from solarline import services_care

    services_care.report_satisfaction(engine, "r8care2", "boss")
    make_escalation_record(engine, "r8care3")
    engine.transition("escalation_record", "r8care3", "in_progress", "boss")
    from solarline import services_care

    services_care.close_escalation(engine, "r8care3", "boss")
    make_service_credit_note(engine, "r8care4")
    from solarline import services_care

    services_care.issue_service_credit(engine, "r8care4", "boss")


def test_care_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_care(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "care", "2027-12-31")
    assert book["complaints_open"] == 0
    assert book["satisfaction_score_total"] == 9
    assert book["escalations_open"] == 0
    assert book["service_credit_cents"] == 25000


def test_care_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_care(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "resolved_complaint_dates_unordered" not in failing
    assert "reported_satisfaction_implausible" not in failing
    assert "closed_escalation_level_invalid" not in failing
    assert "issued_credit_over_invoice" not in failing
    store.execute("UPDATE complaint_case SET due_on = 2027-01-01 WHERE id = 'r8care1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "resolved_complaint_dates_unordered" in failing


def test_care_duplicate_refused(seeded_engine: Engine) -> None:
    make_complaint_case(seeded_engine, "r8care1")
    with pytest.raises(errors.RefusalError) as caught:
        make_complaint_case(seeded_engine, "r8care1dup")
    assert caught.value.code == "duplicate_complaint_case"
    make_satisfaction_survey(seeded_engine, "r8care2")
    with pytest.raises(errors.RefusalError) as caught:
        make_satisfaction_survey(seeded_engine, "r8care2dup")
    assert caught.value.code == "duplicate_satisfaction_survey"
    make_escalation_record(seeded_engine, "r8care3")
    with pytest.raises(errors.RefusalError) as caught:
        make_escalation_record(seeded_engine, "r8care3dup")
    assert caught.value.code == "duplicate_escalation_record"
    make_service_credit_note(seeded_engine, "r8care4")
    with pytest.raises(errors.RefusalError) as caught:
        make_service_credit_note(seeded_engine, "r8care4dup")
    assert caught.value.code == "duplicate_service_credit_note"


def test_care_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "complaint_case", "r8care1")
    cli_seed_record(run_cli, "satisfaction_survey", "r8care2")
    cli_seed_record(run_cli, "escalation_record", "r8care3")
    cli_seed_record(run_cli, "service_credit_note", "r8care4")
    code, out, err = run_cli("--json", "report", "care", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "complaints_open" in book
    assert "satisfaction_score_total" in book
    assert "escalations_open" in book
    assert "service_credit_cents" in book
