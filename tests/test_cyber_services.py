"""Cyber workflows: release, patching, access and vendor risk."""

from solarline import services_cyber
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_access_review,
    make_firmware_release,
    make_patch_campaign,
    make_supplier,
    make_vendor_risk_assessment,
)


def _released(engine: Engine) -> None:
    make_firmware_release(engine)
    services_cyber.approve_release(engine, "fw1", "boss")
    services_cyber.publish_release(engine, "fw1", "boss")


def test_approve_release_requires_checksum(seeded_engine: Engine) -> None:
    make_firmware_release(seeded_engine, checksum="abc123")
    with assert_refusal("release_checksum_short"):
        services_cyber.approve_release(seeded_engine, "fw1", "boss")
    make_firmware_release(seeded_engine, "fw2", version="4.2.2")
    assert services_cyber.approve_release(seeded_engine, "fw2", "boss")["state"] == "approved"
    assert services_cyber.publish_release(seeded_engine, "fw2", "boss")["state"] == "released"
    with assert_refusal("release_not_approved"):
        services_cyber.publish_release(seeded_engine, "fw2", "boss")


def test_campaign_completion_counts_devices_exactly(seeded_engine: Engine) -> None:
    _released(seeded_engine)
    make_patch_campaign(seeded_engine)
    assert services_cyber.start_campaign(seeded_engine, "patch1", "boss")["state"] == "running"
    with assert_refusal("patched_exceeds_total"):
        services_cyber.complete_campaign(seeded_engine, "patch1", 41, "boss")
    done = services_cyber.complete_campaign(seeded_engine, "patch1", 40, "boss")
    assert done["state"] == "completed"
    assert done["devices_patched"] == 40


def test_partial_campaign_is_failed_not_completed(seeded_engine: Engine) -> None:
    _released(seeded_engine)
    make_patch_campaign(seeded_engine)
    services_cyber.start_campaign(seeded_engine, "patch1", "boss")
    done = services_cyber.complete_campaign(seeded_engine, "patch1", 37, "boss")
    assert done["state"] == "failed"
    assert done["devices_patched"] == 37


def test_campaign_needs_released_build(seeded_engine: Engine) -> None:
    make_firmware_release(seeded_engine)
    make_patch_campaign(seeded_engine)
    with assert_refusal("release_not_released"):
        services_cyber.start_campaign(seeded_engine, "patch1", "boss")


def test_withdraw_release_blocked_by_running_campaign(seeded_engine: Engine) -> None:
    _released(seeded_engine)
    make_patch_campaign(seeded_engine)
    services_cyber.start_campaign(seeded_engine, "patch1", "boss")
    with assert_refusal("campaign_running"):
        services_cyber.withdraw_release(seeded_engine, "fw1", "boss")
    services_cyber.complete_campaign(seeded_engine, "patch1", 40, "boss")
    assert services_cyber.withdraw_release(seeded_engine, "fw1", "boss")["state"] == "withdrawn"


def test_complete_access_review_counts(seeded_engine: Engine) -> None:
    make_access_review(seeded_engine)
    seeded_engine.transition("access_review", "review-access1", "in_progress", "boss")
    with assert_refusal("revoked_exceeds_reviewed"):
        services_cyber.complete_access_review(seeded_engine, "review-access1", 10, 11, "boss")
    done = services_cyber.complete_access_review(seeded_engine, "review-access1", 120, 7, "boss")
    assert done["state"] == "completed"
    assert done["accounts_revoked"] == 7


def test_vendor_tier_must_match_score(seeded_engine: Engine) -> None:
    make_supplier(seeded_engine)
    make_vendor_risk_assessment(seeded_engine, score_bp="3200", tier="low")
    with assert_refusal("vendor_tier_mismatch"):
        services_cyber.approve_vendor_risk(seeded_engine, "risk1", "boss")
    assert services_cyber.tier_for_score(3200) == "critical"
    assert services_cyber.tier_for_score(8200) == "low"
    make_vendor_risk_assessment(seeded_engine, "risk2")
    assert services_cyber.approve_vendor_risk(seeded_engine, "risk2", "boss")["state"] == (
        "approved"
    )
