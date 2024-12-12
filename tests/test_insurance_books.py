"""Insurance books, checks and diary assert outcome values."""

import json

from solarline import checks, reports, services_insurance
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, seed_cli


def _seed_insurance(engine: Engine) -> None:
    makers.make_insurance_policy(engine)
    services_insurance.activate_policy(engine, "pol1", "boss")
    makers.make_claim_notice(engine)
    services_insurance.acknowledge_claim(engine, "claim1", "2027-03-17", "boss")
    engine.transition("claim_notice", "claim1", "investigating", "boss")
    makers.make_claim_payment(engine)
    services_insurance.pay_claim(engine, "cpay1", "2027-04-01", "boss")


def test_insurance_book_live_cover(seeded_engine: Engine, store: Store) -> None:
    _seed_insurance(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "insurance", "2028-06-01")
    assert book["active_policies"] == 1
    assert book["by_cover_kind"][0]["live_cover_cents"] == 500_000_000
    assert book["by_cover_kind"][0]["live_premium_cents"] == 4_200_000
    assert [row["id"] for row in book["expired_but_active"]] == ["pol1"]


def test_claims_book_outstanding_reserve(seeded_engine: Engine, store: Store) -> None:
    _seed_insurance(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "claims", "2027-06-01")
    assert book["open_claims"] == 1
    assert book["open_reserve_cents"] == 18_000_000
    row = book["claims"][0]
    assert row["paid_cents"] == 6_000_000
    assert row["outstanding_cents"] == 12_000_000


def test_insurance_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_insurance(seeded_engine)
    store.execute("UPDATE claim_payment SET paid_on = NULL WHERE id = 'cpay1'")
    store.execute("UPDATE insurance_policy SET sum_insured_cents = 0 WHERE id = 'pol1'")
    result = checks.run_checks(store, "2027-06-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "paid_claim_payment_without_day" in failing
    assert "active_policy_without_cover" in failing
    assert "claim_payments_exceed_cover" in failing


def test_insurance_diary_lists_policy_expiry(seeded_engine: Engine, store: Store) -> None:
    _seed_insurance(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "diary", "2028-01-01")
    assert "insurance_policy" in {item["entity"] for item in book["items"]}


def test_insurance_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = run_cli(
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
    code, _, err = run_cli(
        "insurance_policy",
        "create",
        "pol1",
        "--site-id",
        "site1",
        "--insurer",
        "Helios Mutual",
        "--policy-number",
        "HM-2027-114",
        "--cover-kind",
        "property",
        "--sum-insured-cents",
        "5000000.00",
        "--deductible-cents",
        "25000.00",
        "--premium-cents",
        "42000.00",
        "--starts-on",
        "2027-01-01",
        "--ends-on",
        "2028-01-01",
    )
    assert code == 0, err
    code, out, err = run_cli("--json", "activate-policy", "pol1")
    assert code == 0, err
    assert json.loads(out)["state"] == "active"
    code, out, err = run_cli("--json", "report", "insurance", "--as-of", "2027-06-01")
    assert code == 0, err
    assert json.loads(out)["active_policies"] == 1
