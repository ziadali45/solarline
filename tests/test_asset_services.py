"""Asset registry workflows: transfer, retirement, valuation, component."""

import pytest

from solarline import services_assets
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import (
    make_asset_component,
    make_asset_retirement,
    make_asset_transfer,
    make_asset_valuation,
    make_installed_asset,
    seed_payload,
)


def _second_site(engine: Engine) -> None:
    engine.create("site", "site2", seed_payload("site", address="2 Solar Way"), "boss")


def test_complete_transfer_moves_asset(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    _second_site(seeded_engine)
    make_asset_transfer(seeded_engine, to_site_id="site2")
    seeded_engine.transition("asset_transfer", "xfer1", "in_transit", "boss")
    row = services_assets.complete_transfer(seeded_engine, "xfer1", "boss")
    assert row["state"] == "completed"
    assert seeded_engine.show("installed_asset", "asset1", "boss")["site_id"] == "site2"


def test_complete_transfer_same_site_refused(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_transfer(seeded_engine)
    seeded_engine.transition("asset_transfer", "xfer1", "in_transit", "boss")
    with pytest.raises(RefusalError) as caught:
        services_assets.complete_transfer(seeded_engine, "xfer1", "boss")
    assert caught.value.code == "transfer_same_site"


def test_complete_transfer_requires_in_transit(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    _second_site(seeded_engine)
    make_asset_transfer(seeded_engine, to_site_id="site2")
    with pytest.raises(RefusalError) as caught:
        services_assets.complete_transfer(seeded_engine, "xfer1", "boss")
    assert caught.value.code == "transfer_not_in_transit"


def test_complete_retirement_removes_asset(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_retirement(seeded_engine)
    seeded_engine.transition("asset_retirement", "ret1", "approved", "boss")
    row = services_assets.complete_retirement(seeded_engine, "ret1", "boss")
    assert row["state"] == "completed"
    assert seeded_engine.show("installed_asset", "asset1", "boss")["state"] == "removed"


def test_complete_retirement_requires_approval(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_retirement(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_assets.complete_retirement(seeded_engine, "ret1", "boss")
    assert caught.value.code == "retirement_not_approved"


def test_issue_valuation_supersedes_previous(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_valuation(seeded_engine)
    services_assets.issue_valuation(seeded_engine, "val1", "boss")
    make_asset_valuation(seeded_engine, "val2", valued_on="2027-07-01")
    row = services_assets.issue_valuation(seeded_engine, "val2", "boss")
    assert row["state"] == "issued"
    assert seeded_engine.show("asset_valuation", "val1", "boss")["state"] == "superseded"


def test_issue_valuation_requires_draft(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_valuation(seeded_engine)
    services_assets.issue_valuation(seeded_engine, "val1", "boss")
    with pytest.raises(RefusalError) as caught:
        services_assets.issue_valuation(seeded_engine, "val1", "boss")
    assert caught.value.code == "valuation_not_draft"


def test_replace_failed_component(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_component(seeded_engine)
    seeded_engine.transition("asset_component", "comp1", "failed", "boss")
    replacement = services_assets.replace_component(seeded_engine, "comp1", "comp2", "boss")
    assert replacement["state"] == "in_service"
    assert replacement["kind"] == "fan"
    assert seeded_engine.show("asset_component", "comp1", "boss")["state"] == "replaced"


def test_replace_healthy_component_refused(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_component(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_assets.replace_component(seeded_engine, "comp1", "comp2", "boss")
    assert caught.value.code == "component_not_replaceable"
