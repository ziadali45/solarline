"""Community engagement book, checks and CLI assert outcomes."""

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
    make_community_benefit_fund,
    make_neighbour_notification,
    make_planning_objection,
    make_stakeholder_consultation,
)


def _seed_engagement(engine: Engine) -> None:
    make_stakeholder_consultation(engine, "r8engagement1")
    engine.transition("stakeholder_consultation", "r8engagement1", "open", "boss")
    from solarline import services_engagement

    services_engagement.close_consultation(engine, "r8engagement1", "boss")
    make_community_benefit_fund(engine, "r8engagement2")
    from solarline import services_engagement

    services_engagement.disburse_benefit_fund(engine, "r8engagement2", "boss")
    make_planning_objection(engine, "r8engagement3")
    from solarline import services_engagement

    services_engagement.respond_to_objection(engine, "r8engagement3", "boss")
    make_neighbour_notification(engine, "r8engagement4")
    from solarline import services_engagement

    services_engagement.send_neighbour_notification(engine, "r8engagement4", "boss")


def test_engagement_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_engagement(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "engagement", "2027-12-31")
    assert book["consultation_responses"] == 84
    assert book["benefit_disbursed_cents"] == 900000
    assert book["objections_open"] == 0
    assert book["households_notified"] == 240


def test_engagement_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_engagement(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "closed_consultation_terms_invalid" not in failing
    assert "disbursing_benefit_over_fund" not in failing
    assert "responded_objection_dates_unordered" not in failing
    assert "sent_notification_empty" not in failing
    store.execute(
        "UPDATE stakeholder_consultation SET closes_on = 2027-01-01 WHERE id = 'r8engagement1'"
    )
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "closed_consultation_terms_invalid" in failing


def test_engagement_duplicate_refused(seeded_engine: Engine) -> None:
    make_stakeholder_consultation(seeded_engine, "r8engagement1")
    with pytest.raises(errors.RefusalError) as caught:
        make_stakeholder_consultation(seeded_engine, "r8engagement1dup")
    assert caught.value.code == "duplicate_stakeholder_consultation"
    make_community_benefit_fund(seeded_engine, "r8engagement2")
    with pytest.raises(errors.RefusalError) as caught:
        make_community_benefit_fund(seeded_engine, "r8engagement2dup")
    assert caught.value.code == "duplicate_community_benefit_fund"
    make_planning_objection(seeded_engine, "r8engagement3")
    with pytest.raises(errors.RefusalError) as caught:
        make_planning_objection(seeded_engine, "r8engagement3dup")
    assert caught.value.code == "duplicate_planning_objection"
    make_neighbour_notification(seeded_engine, "r8engagement4")
    with pytest.raises(errors.RefusalError) as caught:
        make_neighbour_notification(seeded_engine, "r8engagement4dup")
    assert caught.value.code == "duplicate_neighbour_notification"


def test_engagement_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "stakeholder_consultation", "r8engagement1")
    cli_seed_record(run_cli, "community_benefit_fund", "r8engagement2")
    cli_seed_record(run_cli, "planning_objection", "r8engagement3")
    cli_seed_record(run_cli, "neighbour_notification", "r8engagement4")
    code, out, err = run_cli("--json", "report", "engagement", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "consultation_responses" in book
    assert "benefit_disbursed_cents" in book
    assert "objections_open" in book
    assert "households_notified" in book
