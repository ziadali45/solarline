"""Round-four cross-record invariants at create and transition time."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests.conftest import (
    make_asset_transfer,
    make_campaign,
    make_installed_asset,
    make_lead,
    make_optimisation_run,
    make_savings_commitment,
    make_tariff_period,
    make_tariff_plan,
)


def test_lead_cannot_convert_without_opportunity(seeded_engine: Engine) -> None:
    make_lead(seeded_engine)
    seeded_engine.transition("lead", "lead1", "qualified", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.transition("lead", "lead1", "converted", "boss")
    assert caught.value.code == "converted_without_opportunity"


def test_campaign_inverted_period_refused(seeded_engine: Engine) -> None:
    with pytest.raises(errors.RefusalError) as caught:
        make_campaign(seeded_engine, starts_on="2027-06-01", ends_on="2027-01-01")
    assert caught.value.code == "campaign_period_inverted"


def test_campaign_overspent_create_refused(seeded_engine: Engine) -> None:
    with pytest.raises(errors.RefusalError) as caught:
        make_campaign(seeded_engine, spent_cents="6000.00")
    assert caught.value.code == "campaign_budget_exceeded"


def test_transfer_same_site_refused(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_transfer(seeded_engine, to_site_id="site1")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.transition("asset_transfer", "xfer1", "in_transit", "boss")
    assert caught.value.code == "transfer_same_site"


def test_tariff_window_inverted_refused(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        make_tariff_period(seeded_engine, starts_minute="1260", ends_minute="1020")
    assert caught.value.code == "tariff_window_inverted"


def test_tariff_window_overlap_refused_at_activation(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    make_tariff_period(seeded_engine)
    seeded_engine.transition("tariff_period", "per1", "active", "boss")
    make_tariff_period(
        seeded_engine, "per2", window="shoulder", starts_minute="1200", ends_minute="1320"
    )
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.transition("tariff_period", "per2", "active", "boss")
    assert caught.value.code == "tariff_window_overlap"


def test_commitment_above_model_refused(seeded_engine: Engine) -> None:
    make_tariff_plan(seeded_engine)
    make_optimisation_run(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        make_savings_commitment(seeded_engine, committed_saving_cents="40.00")
    assert caught.value.code == "commitment_exceeds_model"


def test_opportunity_customer_mismatch_refused(seeded_engine: Engine) -> None:
    from tests.conftest import make_customer, make_opportunity

    make_lead(seeded_engine)
    seeded_engine.update("lead", "lead1", {"customer_id": "acme"}, "boss")
    make_customer(seeded_engine, "other", name="Other")
    with pytest.raises(errors.RefusalError) as caught:
        make_opportunity(seeded_engine, customer_id="other")
    assert caught.value.code == "opportunity_customer_mismatch"
