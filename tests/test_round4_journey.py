"""End-to-end round-four journey across CRM, tariff and assets."""

from solarline import (
    checks,
    reports,
    services_assets,
    services_crm,
    services_sweeps,
    services_tariff,
)
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_commercial_journey(seeded_engine: Engine, store: Store) -> None:
    makers.make_lead(seeded_engine)
    services_crm.qualify_lead(seeded_engine, "lead1", 5000, "boss")
    services_crm.convert_lead(
        seeded_engine, "lead1", "acme", "opp1", 1200000, 5000, "2027-03-01", "boss"
    )
    seeded_engine.transition("opportunity", "opp1", "proposal", "boss")
    seeded_engine.transition("opportunity", "opp1", "negotiation", "boss")
    won = services_crm.win_opportunity(seeded_engine, "opp1", "boss")
    assert won["state"] == "won"
    makers.make_tariff_plan(seeded_engine)
    makers.make_tariff_period(seeded_engine)
    seeded_engine.transition("tariff_period", "per1", "active", "boss")
    services_tariff.activate_plan(seeded_engine, "plan1", "boss")
    makers.make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    services_tariff.commit_saving(seeded_engine, "opt1", "save1", 2500, 8000, "2027-03-01", "boss")
    judged = services_tariff.measure_commitment(seeded_engine, "save1", 2600, "2027-04-01", "boss")
    assert judged["state"] == "met"
    book = reports.run_report(store, seeded_engine.catalog, "commitments", "2027-04-02")
    assert book["hit_rate_bp"] == 10000
    result = checks.run_checks(store, "2027-04-02")
    assert result["failures"] == 0


def test_asset_journey_with_sweep(seeded_engine: Engine, store: Store) -> None:
    makers.make_installed_asset(seeded_engine)
    makers.make_asset_component(seeded_engine, installed_on="2020-01-01", expected_life_days="365")
    sweep = services_sweeps.flag_components_past_life(seeded_engine, "2027-06-01", "boss")
    assert sweep["tasks_opened"] == 1
    seeded_engine.transition("asset_component", "comp1", "degraded", "boss")
    replacement = services_assets.replace_component(seeded_engine, "comp1", "comp2", "boss")
    assert replacement["state"] == "in_service"
    makers.make_asset_valuation(seeded_engine)
    issued = services_assets.issue_valuation(seeded_engine, "val1", "boss")
    assert issued["state"] == "issued"
    book = reports.run_report(store, seeded_engine.catalog, "valuations", "2027-06-01")
    issued_rows = book["issued"]
    assert isinstance(issued_rows, list) and len(issued_rows) == 1


def test_campaign_journey(seeded_engine: Engine, store: Store) -> None:
    makers.make_campaign(seeded_engine)
    seeded_engine.transition("campaign", "camp1", "running", "boss")
    spent = services_crm.record_campaign_spend(seeded_engine, "camp1", 50000, "boss")
    assert int(spent["spent_cents"]) == 170000
    book = reports.run_report(store, seeded_engine.catalog, "campaigns", "2027-02-01")
    campaigns = book["campaigns"]
    assert isinstance(campaigns, list)
    assert campaigns[0]["remaining_cents"] == 330000
