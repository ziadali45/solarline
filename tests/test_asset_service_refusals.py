"""Asset workflow refusals: missing, misplaced and removed assets."""

import pytest

from solarline import services_assets
from solarline.engine import Engine
from solarline.errors import DomainError, RefusalError
from tests.conftest import (
    make_asset_component,
    make_asset_retirement,
    make_asset_transfer,
    make_installed_asset,
    seed_payload,
)


def test_complete_missing_transfer(seeded_engine: Engine) -> None:
    with pytest.raises(DomainError):
        services_assets.complete_transfer(seeded_engine, "ghost", "boss")


def test_transfer_asset_not_at_origin_refused(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    seeded_engine.create("site", "site2", seed_payload("site", address="2 Solar Way"), "boss")
    make_asset_transfer(seeded_engine, from_site_id="site2", to_site_id="site1")
    seeded_engine.transition("asset_transfer", "xfer1", "in_transit", "boss")
    with pytest.raises(RefusalError) as caught:
        services_assets.complete_transfer(seeded_engine, "xfer1", "boss")
    assert caught.value.code == "asset_not_at_origin"


def test_retire_removed_asset_refused(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_retirement(seeded_engine)
    seeded_engine.transition("asset_retirement", "ret1", "approved", "boss")
    seeded_engine.transition("installed_asset", "asset1", "removed", "boss")
    with pytest.raises(RefusalError) as caught:
        services_assets.complete_retirement(seeded_engine, "ret1", "boss")
    assert caught.value.code == "asset_already_removed"


def test_replace_healthy_component_refused(seeded_engine: Engine) -> None:
    make_installed_asset(seeded_engine)
    make_asset_component(seeded_engine)
    with pytest.raises(RefusalError):
        services_assets.replace_component(seeded_engine, "comp1", "comp2", "boss")


def test_issue_missing_valuation(seeded_engine: Engine) -> None:
    with pytest.raises(DomainError):
        services_assets.issue_valuation(seeded_engine, "ghost", "boss")
