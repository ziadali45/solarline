"""Community engagement book, checks and CLI assert outcomes."""

from solarline import reports, services_engagement
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_community_benefit_fund,
    make_neighbour_notification,
    make_planning_objection,
    make_stakeholder_consultation,
)


def _seed_engagement(engine: Engine) -> None:
    make_stakeholder_consultation(engine, "r8engagement1")
    engine.transition("stakeholder_consultation", "r8engagement1", "open", "boss")
    services_engagement.close_consultation(engine, "r8engagement1", "boss")
    make_community_benefit_fund(engine, "r8engagement2")
    services_engagement.disburse_benefit_fund(engine, "r8engagement2", "boss")
    make_planning_objection(engine, "r8engagement3")
    services_engagement.respond_to_objection(engine, "r8engagement3", "boss")
    make_neighbour_notification(engine, "r8engagement4")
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
    assert_checks_clean(
        store,
        (
            "closed_consultation_terms_invalid",
            "disbursing_benefit_over_fund",
            "responded_objection_dates_unordered",
            "sent_notification_empty",
        ),
    )
    store.execute(
        "UPDATE stakeholder_consultation SET closes_on = 2027-01-01 WHERE id = 'r8engagement1'"
    )
    assert "closed_consultation_terms_invalid" in failing_checks(store)


def test_engagement_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_stakeholder_consultation, "r8engagement1", "stakeholder_consultation"
    )
    assert_duplicate(
        seeded_engine, make_community_benefit_fund, "r8engagement2", "community_benefit_fund"
    )
    assert_duplicate(seeded_engine, make_planning_objection, "r8engagement3", "planning_objection")
    assert_duplicate(
        seeded_engine, make_neighbour_notification, "r8engagement4", "neighbour_notification"
    )


def test_engagement_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "engagement",
        (
            "stakeholder_consultation",
            "community_benefit_fund",
            "planning_objection",
            "neighbour_notification",
        ),
        (
            "consultation_responses",
            "benefit_disbursed_cents",
            "objections_open",
            "households_notified",
        ),
    )
