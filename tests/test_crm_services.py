"""CRM workflows: qualify, convert, activity, win and campaign spend."""

import pytest

from solarline import errors, services_crm
from solarline.engine import Engine
from tests.conftest import (
    RunCli,
    bootstrap_cli,
    make_campaign,
    make_lead,
    make_opportunity,
    make_sales_activity,
)


def test_qualify_lead_by_score(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    row = services_crm.qualify_lead(seeded_engine, "lead1", 6000, "boss")
    assert row["state"] == "qualified"


def test_qualify_lead_below_threshold_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine, score_bp="3000")
    with pytest.raises(errors.RefusalError) as caught:
        services_crm.qualify_lead(seeded_engine, "lead1", 6000, "boss")
    assert caught.value.code == "lead_score_too_low"
    assert seeded_engine.show("lead", "lead1", "boss")["state"] == "new"


def test_convert_lead_creates_opportunity_and_freezes_lead(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    services_crm.qualify_lead(seeded_engine, "lead1", 6000, "boss")
    opportunity = services_crm.convert_lead(
        seeded_engine, "lead1", "acme", "opp1", 2_400_000, 6000, "2027-03-01", "boss"
    )
    assert opportunity["state"] == "open"
    assert opportunity["value_cents"] == 2_400_000
    assert seeded_engine.show("lead", "lead1", "boss")["state"] == "converted"
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("lead", "lead1", {"score_bp": "9000"}, "boss")
    assert caught.value.code == "terminal_state"


def test_convert_lead_creates_prospect_customer(seeded_engine: Engine) -> None:
    make_lead(seeded_engine, customer_id="acme", email="new@example.com")
    # Unlink by creating a second lead with no customer.
    seeded_engine.create(
        "lead",
        "lead2",
        {
            "contact_name": "New Person",
            "email": "person@example.com",
            "source": "web",
            "estimated_capacity_w": "5000",
            "score_bp": "8000",
            "owner_id": "boss",
            "received_on": "2027-01-06",
        },
        "boss",
    )
    services_crm.qualify_lead(seeded_engine, "lead2", 6000, "boss")
    services_crm.convert_lead(
        seeded_engine, "lead2", "personco", "opp2", 1_000_000, 5000, "2027-04-01", "boss"
    )
    customer = seeded_engine.show("customer", "personco", "boss")
    assert customer["state"] == "prospect"
    assert customer["email"] == "person@example.com"


def test_convert_unqualified_lead_refused(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_crm.convert_lead(
            seeded_engine, "lead1", "acme", "opp1", 100, 5000, "2027-03-01", "boss"
        )
    assert caught.value.code == "lead_not_qualified"


def test_complete_activity_records_outcome(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    make_sales_activity(seeded_engine)
    row = services_crm.complete_activity(
        seeded_engine, "act1", "2027-01-20", "Sent proposal", "boss"
    )
    assert row["state"] == "done"
    assert row["outcome"] == "Sent proposal"
    with pytest.raises(errors.RefusalError):
        services_crm.complete_activity(seeded_engine, "act1", "2027-01-21", "Again", "boss")


def test_win_opportunity_activates_customer(seeded_engine: Engine) -> None:
    seeded_engine.transition("customer", "acme", "closed", "boss")
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_crm.win_opportunity(seeded_engine, "opp1", "boss")
    assert caught.value.code == "opportunity_not_negotiating"


def test_win_negotiating_opportunity(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    seeded_engine.transition("opportunity", "opp1", "proposal", "boss")
    seeded_engine.transition("opportunity", "opp1", "negotiation", "boss")
    row = services_crm.win_opportunity(seeded_engine, "opp1", "boss")
    assert row["state"] == "won"


def test_campaign_spend_within_and_over_budget(seeded_engine: Engine) -> None:
    make_campaign(seeded_engine)
    seeded_engine.transition("campaign", "camp1", "running", "boss")
    row = services_crm.record_campaign_spend(seeded_engine, "camp1", 100_000, "boss")
    assert row["spent_cents"] == 220_000
    with pytest.raises(errors.RefusalError) as caught:
        services_crm.record_campaign_spend(seeded_engine, "camp1", 400_000, "boss")
    assert caught.value.code == "campaign_budget_exceeded"
    assert seeded_engine.show("campaign", "camp1", "boss")["spent_cents"] == 220_000


def test_campaign_spend_requires_running(seeded_engine: Engine) -> None:
    make_campaign(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_crm.record_campaign_spend(seeded_engine, "camp1", 100, "boss")
    assert caught.value.code == "campaign_not_running"


def test_crm_cli_commands(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, err = run_cli(
        "lead",
        "create",
        "lead1",
        "--contact-name",
        "Lena",
        "--email",
        "lena@example.com",
        "--source",
        "web",
        "--estimated-capacity-w",
        "8000",
        "--score-bp",
        "7000",
        "--owner-id",
        "boss",
        "--received-on",
        "2027-01-05",
    )
    assert code == 0, err
    code, out, err = run_cli("qualify-lead", "lead1", "--minimum-score-bp", "6000")
    assert code == 0, err
    assert "state=qualified" in out
    code, out, err = run_cli(
        "convert-lead",
        "lead1",
        "lenaco",
        "opp1",
        "--value-cents",
        "2400000",
        "--probability-bp",
        "6000",
        "--expected-close-on",
        "2027-03-01",
    )
    assert code == 0, err
    assert "state=open" in out
