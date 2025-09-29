"""Asset registry books and reconciliation checks."""

from solarline import checks, reports, services_assets
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    make_asset_component,
    make_asset_retirement,
    make_asset_transfer,
    make_asset_valuation,
    make_installed_asset,
    seed_payload,
)


def _seed_asset(engine: Engine) -> None:
    make_installed_asset(engine)
    make_asset_component(engine)
    make_asset_valuation(engine)


def test_component_book_past_life(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "components", "2027-06-01")
    assert book["past_expected_life"] == []
    assert book["unhealthy_rate_bp"] == 0
    later = reports.run_report(store, seeded_engine.catalog, "components", "2033-01-01")
    past = later["past_expected_life"]
    assert isinstance(past, list)
    assert [row["id"] for row in past] == ["comp1"]
    assert later["past_life_replacement_cents"] == 25_000


def test_transfer_book_stuck(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    seeded_engine.create("site", "site2", seed_payload("site", address="2 Solar Way"), "boss")
    make_asset_transfer(seeded_engine, to_site_id="site2")
    seeded_engine.transition("asset_transfer", "xfer1", "in_transit", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "asset-transfers", "2027-05-11")
    stuck = book["stuck_in_transit"]
    assert isinstance(stuck, list)
    assert stuck[0]["days_in_transit"] == 10


def test_retirement_book_net(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    make_asset_retirement(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "retirements", "2032-03-01")
    by_method = book["by_method"]
    assert isinstance(by_method, list)
    assert by_method[0]["net_cents"] == 18_000
    pending = book["pending"]
    assert isinstance(pending, list)
    assert [row["id"] for row in pending] == ["ret1"]


def test_valuation_book_variance(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    services_assets.issue_valuation(seeded_engine, "val1", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "valuations", "2027-06-02")
    assert book["book_value_cents"] == 900_000
    assert book["market_value_cents"] == 850_000
    assert book["variance_cents"] == -50_000
    impaired = book["impaired_assets"]
    assert isinstance(impaired, list)
    assert [row["asset_id"] for row in impaired] == ["asset1"]


def _failing(store: Store) -> set[str]:
    result = checks.run_checks(store, "2027-06-01")
    return {c["check"] for c in result["checks"] if c["status"] == "fail"}


def test_transfer_destination_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    seeded_engine.create("site", "site2", seed_payload("site", address="2 Solar Way"), "boss")
    make_asset_transfer(seeded_engine, to_site_id="site2")
    seeded_engine.transition("asset_transfer", "xfer1", "in_transit", "boss")
    seeded_engine.transition("asset_transfer", "xfer1", "completed", "boss")
    assert "transfer_completed_asset_at_destination" in _failing(store)


def test_retirement_removed_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    make_asset_retirement(seeded_engine)
    seeded_engine.transition("asset_retirement", "ret1", "approved", "boss")
    seeded_engine.transition("asset_retirement", "ret1", "completed", "boss")
    assert "retirement_completed_asset_removed" in _failing(store)


def test_single_issued_valuation_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    services_assets.issue_valuation(seeded_engine, "val1", "boss")
    make_asset_valuation(seeded_engine, "val2", valued_on="2027-07-01")
    seeded_engine.transition("asset_valuation", "val2", "issued", "boss")
    assert "valuation_single_issued_per_asset" in _failing(store)


def test_component_on_removed_asset_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_asset(seeded_engine)
    seeded_engine.transition("installed_asset", "asset1", "removed", "boss")
    assert "component_on_removed_asset" in _failing(store)
    assert len(checks.CHECKS) == 189
