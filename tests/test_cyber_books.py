"""Cyber books, checks, invariants and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_cyber
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, seed_cli


def _seed_cyber(engine: Engine) -> None:
    makers.make_firmware_release(engine)
    services_cyber.approve_release(engine, "fw1", "boss")
    services_cyber.publish_release(engine, "fw1", "boss")
    makers.make_patch_campaign(engine)
    services_cyber.start_campaign(engine, "patch1", "boss")
    services_cyber.complete_campaign(engine, "patch1", 40, "boss")
    makers.make_access_review(engine)
    engine.transition("access_review", "review-access1", "in_progress", "boss")
    services_cyber.complete_access_review(engine, "review-access1", 120, 7, "boss")
    makers.make_supplier(engine)
    makers.make_vendor_risk_assessment(engine)
    services_cyber.approve_vendor_risk(engine, "risk1", "boss")


def test_firmware_book_patch_coverage(seeded_engine: Engine, store: Store) -> None:
    _seed_cyber(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "firmware", "2027-06-01")
    assert book["devices_in_scope"] == 40
    assert book["devices_patched"] == 40
    assert book["campaigns"][0]["patched_bp"] == 10_000
    assert book["by_device_kind"][0]["released"] == 1


def test_security_book_revoked_share(seeded_engine: Engine, store: Store) -> None:
    _seed_cyber(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "security", "2028-06-01")
    assert book["accounts_reviewed"] == 120
    assert book["accounts_revoked"] == 7
    assert book["revoked_bp"] == 583
    assert [row["id"] for row in book["stale_assessments"]] == ["risk1"]
    assert book["overdue_reviews"] == []


def test_cyber_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_cyber(seeded_engine)
    store.execute("UPDATE patch_campaign SET devices_patched = 41 WHERE id = 'patch1'")
    store.execute("UPDATE vendor_risk_assessment SET tier = 'critical' WHERE id = 'risk1'")
    result = checks.run_checks(store, "2027-06-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "campaign_patched_exceeds_total" in failing
    assert "vendor_tier_score_mismatch" in failing


def test_cyber_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_firmware_release(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_firmware_release(seeded_engine, "fw2")
    assert caught.value.code == "duplicate_firmware_version"


def test_cyber_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = cli_create_attempt(run_cli, "firmware_release", "fw1")
    assert code == 0, err
    code, out, err = run_cli("--json", "approve-release", "fw1")
    assert code == 0, err
    assert json.loads(out)["state"] == "approved"
    code, out, err = run_cli("--json", "publish-release", "fw1")
    assert code == 0, err
    assert json.loads(out)["state"] == "released"
    code, out, err = run_cli("--json", "report", "firmware", "--as-of", "2027-06-01")
    assert code == 0, err
    assert json.loads(out)["by_device_kind"][0]["released"] == 1
