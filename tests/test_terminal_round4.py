"""Terminal round-four records refuse updates."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests import conftest as makers


def test_converted_lead_frozen(seeded_engine: Engine) -> None:
    makers.make_lead(seeded_engine)
    makers.make_opportunity(seeded_engine)
    seeded_engine.transition("lead", "lead1", "qualified", "boss")
    seeded_engine.transition("lead", "lead1", "converted", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("lead", "lead1", {"score_bp": "9000"}, "boss")
    assert caught.value.code == "terminal_state"


def test_won_opportunity_frozen(seeded_engine: Engine) -> None:
    makers.make_lead(seeded_engine)
    makers.make_opportunity(seeded_engine)
    seeded_engine.transition("opportunity", "opp1", "proposal", "boss")
    seeded_engine.transition("opportunity", "opp1", "negotiation", "boss")
    seeded_engine.transition("opportunity", "opp1", "won", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("opportunity", "opp1", {"value_cents": "1.00"}, "boss")
    assert caught.value.code == "terminal_state"


def test_expired_plan_frozen(seeded_engine: Engine) -> None:
    makers.make_tariff_plan(seeded_engine)
    seeded_engine.transition("tariff_plan", "plan1", "expired", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("tariff_plan", "plan1", {"supplier_name": "Other"}, "boss")
    assert caught.value.code == "terminal_state"


def test_completed_transfer_frozen(seeded_engine: Engine) -> None:
    makers.make_installed_asset(seeded_engine)
    seeded_engine.create(
        "site", "site2", makers.seed_payload("site", address="2 Solar Way"), "boss"
    )
    makers.make_asset_transfer(seeded_engine, to_site_id="site2")
    seeded_engine.transition("asset_transfer", "xfer1", "in_transit", "boss")
    seeded_engine.transition("asset_transfer", "xfer1", "completed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("asset_transfer", "xfer1", {"reason": "upgrade"}, "boss")
    assert caught.value.code == "terminal_state"
