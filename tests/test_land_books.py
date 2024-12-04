"""Land books, checks, invariants and diary assert outcome values."""

import json

import pytest

from solarline import checks, errors, reports, services_land
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, seed_cli


def _seed_land(engine: Engine) -> None:
    makers.make_land_lease(engine)
    services_land.activate_lease(engine, "lease1", "boss")
    makers.make_rent_review(engine)
    makers.make_easement(engine)
    engine.transition("easement", "ease1", "granted", "boss")
    services_land.register_easement(engine, "ease1", "boss")
    makers.make_reinstatement_bond(engine)
    services_land.activate_bond(engine, "bond1", "boss")


def test_land_book_rent_and_reviews(seeded_engine: Engine, store: Store) -> None:
    _seed_land(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "land", "2043-01-01")
    assert book["lease_count"] == 1
    assert book["live_leases"] == 1
    assert book["live_rent_cents"] == 1_200_000
    assert book["breaks_passed_unserved"] == 1
    assert book["leases"][0]["open_reviews"] == 1
    assert book["open_reviews"][0]["proposed_rent_cents"] == 1_320_000


def test_easement_and_bond_books(seeded_engine: Engine, store: Store) -> None:
    _seed_land(seeded_engine)
    easements = reports.run_report(store, seeded_engine.catalog, "easements", "2027-06-01")
    assert easements["easement_count"] == 1
    assert easements["registered_bp"] == 10_000
    assert easements["by_kind"][0]["total_width_mm"] == 3000
    bonds = reports.run_report(store, seeded_engine.catalog, "bonds", "2027-06-01")
    assert bonds["active_cover_cents"] == 25_000_000
    assert bonds["leases_without_bond"] == []
    empty = reports.run_report(store, seeded_engine.catalog, "easements", "2027-06-01")
    assert empty["registered_bp"] == 10_000


def test_land_checks_catch_planted_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_land(seeded_engine)
    store.execute("UPDATE land_lease SET annual_rent_cents = 0 WHERE id = 'lease1'")
    store.execute("UPDATE reinstatement_bond SET expires_on = '2027-01-01' WHERE id = 'bond1'")
    result = checks.run_checks(store, "2027-06-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "active_lease_without_rent" in failing
    assert "bond_expired_but_active" in failing


def test_land_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_land_lease(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_land_lease(seeded_engine, "lease2")
    assert caught.value.code == "duplicate_live_lease"
    makers.make_rent_review(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_rent_review(seeded_engine, "review2")
    assert caught.value.code == "duplicate_open_review"
    makers.make_easement(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_easement(seeded_engine, "ease2")
    assert caught.value.code == "duplicate_easement"


def test_land_diary_lists_deadlines(seeded_engine: Engine, store: Store) -> None:
    _seed_land(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "diary", "2052-06-01")
    entities = {item["entity"] for item in book["items"]}
    assert {"land_lease", "rent_review", "reinstatement_bond"} <= entities


def test_land_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, out, err = run_cli(
        "site",
        "create",
        "site1",
        "--customer-id",
        "acme",
        "--address",
        "1 Solar Way",
        "--latitude-microdeg",
        "30044000",
        "--longitude-microdeg",
        "31235700",
        "--mounting",
        "ground",
        "--usable-area-m2",
        "40000",
        "--grid-region",
        "north",
    )
    assert code == 0, err
    code, out, err = run_cli(
        "land_lease",
        "create",
        "lease1",
        "--site-id",
        "site1",
        "--landlord",
        "Hartley Estates",
        "--parcel-ref",
        "HE-114",
        "--annual-rent-cents",
        "12000.00",
        "--indexation-bp",
        "250",
        "--starts-on",
        "2027-01-01",
        "--ends-on",
        "2052-01-01",
        "--break-on",
        "2042-01-01",
    )
    assert code == 0, err
    code, out, err = run_cli("--json", "activate-lease", "lease1")
    assert code == 0, err
    assert json.loads(out)["state"] == "active"
    code, out, err = run_cli("--json", "report", "land", "--as-of", "2027-06-01")
    assert code == 0, err
    assert json.loads(out)["live_rent_cents"] == 1_200_000
    code, out, err = run_cli("serve-break", "lease1", "--served-on", "2042-06-01")
    assert code == 1
    assert "break_notice_late" in err
