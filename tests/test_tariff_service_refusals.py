"""Tariff workflow refusals: missing, inverted and already-judged."""

import pytest

from solarline import services_tariff
from solarline.engine import Engine
from solarline.errors import DomainError, RefusalError
from tests.conftest import (
    make_optimisation_run,
    make_savings_commitment,
    make_tariff_period,
    make_tariff_plan,
)


def test_activate_missing_plan(seeded_engine: Engine) -> None:
    with pytest.raises(DomainError):
        services_tariff.activate_plan(seeded_engine, "ghost", "boss")


def test_activate_inverted_plan_refused(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine, valid_from="2027-12-31", valid_until="2027-01-01")
    make_tariff_period(seeded_engine)
    seeded_engine.transition("tariff_period", "per1", "active", "boss")
    with pytest.raises(RefusalError) as caught:
        services_tariff.activate_plan(seeded_engine, "plan1", "boss")
    assert caught.value.code == "plan_period_inverted"


def test_issue_inverted_run_refused(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    make_optimisation_run(seeded_engine, period_start="2027-02-28", period_end="2027-02-01")
    with pytest.raises(RefusalError) as caught:
        services_tariff.issue_run(seeded_engine, "opt1", "boss")
    assert caught.value.code == "run_period_inverted"


def test_commit_against_draft_run_refused(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    with pytest.raises(RefusalError):
        services_tariff.commit_saving(
            seeded_engine, "opt1", "save1", 2500, 8000, "2027-03-01", "boss"
        )


def test_measure_judged_commitment_refused(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    services_tariff.issue_run(seeded_engine, "opt1", "boss")
    make_savings_commitment(seeded_engine)
    services_tariff.measure_commitment(seeded_engine, "save1", 2600, "2027-04-01", "boss")
    with pytest.raises(RefusalError) as caught:
        services_tariff.measure_commitment(seeded_engine, "save1", 2700, "2027-04-02", "boss")
    assert caught.value.code == "commitment_not_open"
