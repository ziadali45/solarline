"""Tariff workflows: activation, issue, commitment and measurement."""

import pytest

from solarline import services_tariff
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import make_optimisation_run, make_tariff_period, make_tariff_plan


def _active_plan(engine: Engine) -> None:
    make_tariff_plan(engine)
    make_tariff_period(engine)
    seeded_period_active(engine)


def seeded_period_active(engine: Engine) -> None:
    engine.transition("tariff_period", "per1", "active", "boss")


def test_activate_plan_supersedes_previous(seeded_engine: Engine) -> None:
    _active_plan(seeded_engine)
    row = services_tariff.activate_plan(seeded_engine, "plan1", "boss")
    assert row["state"] == "active"
    make_tariff_plan(seeded_engine, "plan2", plan_code="TOU-2028")
    make_tariff_period(seeded_engine, "per2", plan_id="plan2")
    seeded_engine.transition("tariff_period", "per2", "active", "boss")
    services_tariff.activate_plan(seeded_engine, "plan2", "boss")
    assert seeded_engine.show("tariff_plan", "plan1", "boss")["state"] == "superseded"
    assert seeded_engine.show("tariff_plan", "plan2", "boss")["state"] == "active"


def test_activate_plan_without_periods_refused(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_tariff.activate_plan(seeded_engine, "plan1", "boss")
    assert caught.value.code == "plan_without_periods"


def test_issue_run_beats_baseline(seeded_engine: Engine) -> None:
    _active_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    row = services_tariff.issue_run(seeded_engine, "opt1", "boss")
    assert row["state"] == "issued"


def test_issue_run_without_saving_refused(seeded_engine: Engine) -> None:
    _active_plan(seeded_engine)
    make_optimisation_run(seeded_engine, optimised_cost_cents="19000")
    with pytest.raises(RefusalError) as caught:
        services_tariff.issue_run(seeded_engine, "opt1", "boss")
    assert caught.value.code == "run_no_saving"


def test_commit_and_measure_met(seeded_engine: Engine) -> None:
    _active_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    commitment = services_tariff.commit_saving(
        seeded_engine, "opt1", "save1", 2500, 8000, "2027-03-01", "boss"
    )
    assert commitment["customer_id"] == "acme"
    row = services_tariff.measure_commitment(seeded_engine, "save1", 2600, "2027-04-01", "boss")
    assert row["state"] == "met"
    assert row["measured_saving_cents"] == 2600


def test_measure_missed(seeded_engine: Engine) -> None:
    _active_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    services_tariff.commit_saving(seeded_engine, "opt1", "save1", 2500, 8000, "2027-03-01", "boss")
    row = services_tariff.measure_commitment(seeded_engine, "save1", 1000, "2027-04-01", "boss")
    assert row["state"] == "missed"


def test_commitment_exceeds_model_refused(seeded_engine: Engine) -> None:
    _active_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    with pytest.raises(RefusalError) as caught:
        services_tariff.commit_saving(
            seeded_engine, "opt1", "save1", 999_999, 8000, "2027-03-01", "boss"
        )
    assert caught.value.code == "commitment_exceeds_model"


def test_commitment_requires_issued_run(seeded_engine: Engine) -> None:
    _active_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_tariff.commit_saving(
            seeded_engine, "opt1", "save1", 1000, 8000, "2027-03-01", "boss"
        )
    assert caught.value.code == "run_not_issued"
