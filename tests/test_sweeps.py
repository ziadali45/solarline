"""Sweeps move stale work once and are safe to re-run."""

from solarline import services_sweeps, services_tariff
from solarline.engine import Engine
from tests.conftest import (
    make_asset_component,
    make_installed_asset,
    make_lead,
    make_opportunity,
    make_sales_activity,
    make_tariff_period,
    make_tariff_plan,
)


def test_nurture_stale_leads_once(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    result = services_sweeps.nurture_stale_leads(seeded_engine, "2027-02-15", 14, "boss")
    assert result["nurtured"] == 1
    assert seeded_engine.show("lead", "lead1", "boss")["state"] == "nurture"
    again = services_sweeps.nurture_stale_leads(seeded_engine, "2027-02-15", 14, "boss")
    assert again["nurtured"] == 0


def test_fresh_lead_not_nurtured(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    result = services_sweeps.nurture_stale_leads(seeded_engine, "2027-01-20", 14, "boss")
    assert result["nurtured"] == 0


def test_escalate_overdue_activity_idempotent(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    make_sales_activity(seeded_engine)
    result = services_sweeps.escalate_overdue_activities(seeded_engine, "2027-02-01", "boss")
    assert result["overdue"] == 1
    assert result["tasks_opened"] == 1
    again = services_sweeps.escalate_overdue_activities(seeded_engine, "2027-02-01", "boss")
    assert again["tasks_opened"] == 0
    task = seeded_engine.show("task", "esc-act1", "boss")
    assert task["priority"] == "high"


def test_expire_lapsed_tariff_plan(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    make_tariff_period(seeded_engine)
    seeded_engine.transition("tariff_period", "per1", "active", "boss")
    services_tariff.activate_plan(seeded_engine, "plan1", "boss")
    result = services_sweeps.expire_tariff_plans(seeded_engine, "2028-01-15", "boss")
    assert result["expired"] == 1
    assert seeded_engine.show("tariff_plan", "plan1", "boss")["state"] == "expired"


def test_flag_component_past_life(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_component(seeded_engine, installed_on="2020-01-01", expected_life_days="365")
    result = services_sweeps.flag_components_past_life(seeded_engine, "2027-06-01", "boss")
    assert result["past_life"] == 1
    assert result["tasks_opened"] == 1
    again = services_sweeps.flag_components_past_life(seeded_engine, "2027-06-01", "boss")
    assert again["tasks_opened"] == 0
