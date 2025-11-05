"""Tariff books and reconciliation checks."""

from solarline import checks, reports, services_tariff
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import make_optimisation_run, make_tariff_period, make_tariff_plan


def _live_plan(engine: Engine) -> None:
    make_tariff_plan(engine)
    make_tariff_period(engine)
    engine.transition("tariff_period", "per1", "active", "boss")
    services_tariff.activate_plan(engine, "plan1", "boss")


def test_tariff_book_active_plan(seeded_engine: Engine, store: Store) -> None:
    _live_plan(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "tariffs", "2027-06-01")
    plans = book["active_plans"]
    assert isinstance(plans, list)
    assert plans[0]["active_periods"] == 1
    assert plans[0]["cheapest_cents_per_kwh"] == 42
    assert book["expired_but_active"] == []
    later = reports.run_report(store, seeded_engine.catalog, "tariffs", "2028-01-15")
    expired = later["expired_but_active"]
    assert isinstance(expired, list)
    assert [row["id"] for row in expired] == ["plan1"]


def test_optimisation_book_saving(seeded_engine: Engine, store: Store) -> None:
    _live_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "optimisation", "2027-03-01")
    assert book["modelled_saving_cents"] == 3000
    assert book["shifted_wh"] == 120000
    by_strategy = book["by_strategy"]
    assert isinstance(by_strategy, list)
    assert by_strategy[0]["saving_rate_bp"] == 1666


def test_commitment_book_hit_rate(seeded_engine: Engine, store: Store) -> None:
    _live_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    services_tariff.commit_saving(seeded_engine, "opt1", "save1", 2500, 8000, "2027-03-01", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "commitments", "2027-03-02")
    assert book["committed_cents"] == 2500
    assert book["hit_rate_bp"] is None
    services_tariff.measure_commitment(seeded_engine, "save1", 2600, "2027-04-01", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "commitments", "2027-04-02")
    assert book["hit_rate_bp"] == 10000
    assert book["measured_cents"] == 2600


def _failing(store: Store) -> set[str]:
    result = checks.run_checks(store, "2027-06-01")
    return {c["check"] for c in result["checks"] if c["status"] == "fail"}


def test_single_active_plan_drift(seeded_engine: Engine, store: Store) -> None:
    _live_plan(seeded_engine)
    make_tariff_plan(seeded_engine, "plan2", plan_code="TOU-2028")
    seeded_engine.transition("tariff_plan", "plan2", "active", "boss")
    assert "tariff_single_active_plan_per_customer" in _failing(store)


def test_period_window_inverted_drift(seeded_engine: Engine, store: Store) -> None:
    make_tariff_plan(seeded_engine)
    make_tariff_period(seeded_engine)
    store.execute(
        "UPDATE tariff_period SET starts_minute = 1260, ends_minute = 1020 WHERE id = 'per1'"
    )
    assert "tariff_period_window_inverted" in _failing(store)


def test_issued_without_saving_drift(seeded_engine: Engine, store: Store) -> None:
    _live_plan(seeded_engine)
    make_optimisation_run(seeded_engine, optimised_cost_cents="19000")
    seeded_engine.transition("optimisation_run", "opt1", "issued", "boss")
    assert "optimisation_issued_without_saving" in _failing(store)


def test_judged_without_measurement_drift(seeded_engine: Engine, store: Store) -> None:
    _live_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    services_tariff.commit_saving(seeded_engine, "opt1", "save1", 2500, 8000, "2027-03-01", "boss")
    seeded_engine.transition("savings_commitment", "save1", "measured", "boss")
    seeded_engine.transition("savings_commitment", "save1", "met", "boss")
    assert "commitment_judged_without_measurement" in _failing(store)
    assert len(checks.CHECKS) == 201
