"""Cyber workflows: firmware release, patching and access reviews.

A release is approved only with a stated checksum, a campaign
runs only against a released build, and completion means every
device in scope was patched or the campaign is recorded failed.
Vendor tier must agree with the assessed score, so a critical
vendor cannot be filed as low risk by choosing a nicer label.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow

_TIER_FLOORS = (("low", 8000), ("medium", 6000), ("high", 4000), ("critical", 0))


def tier_for_score(score_bp: int) -> str:
    """Risk tier a score earns: higher score, lower risk."""
    validation.require_bp("score_bp", score_bp)
    for tier, floor in _TIER_FLOORS:
        if score_bp >= floor:
            return tier
    return "critical"


def approve_release(engine: engine.Engine, release_id: str, actor: str) -> store.Row:
    """Approve a draft release that states a verifiable checksum."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        release = workflow.fetch_in_state(
            engine, "firmware_release", release_id, "draft", "release_not_draft"
        )
        if len(str(release["checksum"])) < 16:
            raise errors.RefusalError(
                "release_checksum_short", "checksum must state at least 16 characters"
            )
        return engine.transition("firmware_release", release_id, "approved", actor)


def publish_release(engine: engine.Engine, release_id: str, actor: str) -> store.Row:
    """Publish an approved release to the fleet."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        workflow.fetch_in_state(
            engine, "firmware_release", release_id, "approved", "release_not_approved"
        )
        return engine.transition("firmware_release", release_id, "released", actor)


def withdraw_release(engine: engine.Engine, release_id: str, actor: str) -> store.Row:
    """Withdraw a release with no patch campaign still running on it."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        release = engine.store.fetch_required("firmware_release", release_id)
        if release["state"] == "withdrawn":
            raise errors.RefusalError("release_withdrawn", "release is already withdrawn")
        running = engine.store.query_one(
            "SELECT id FROM patch_campaign WHERE release_id = ? AND state = 'running' LIMIT 1",
            (release_id,),
        )
        if running is not None:
            raise errors.RefusalError(
                "campaign_running", f"patch campaign {running['id']} is still running"
            )
        return engine.transition("firmware_release", release_id, "withdrawn", actor)


def start_campaign(engine: engine.Engine, campaign_id: str, actor: str) -> store.Row:
    """Start a planned campaign against a released build with devices."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        campaign = workflow.fetch_in_state(
            engine, "patch_campaign", campaign_id, "planned", "campaign_not_planned"
        )
        release = engine.store.fetch_required("firmware_release", str(campaign["release_id"]))
        if release["state"] != "released":
            raise errors.RefusalError(
                "release_not_released", f"firmware release {release['id']} is {release['state']}"
            )
        if int(campaign["devices_total"]) <= 0:
            raise errors.RefusalError("campaign_no_devices", "campaign states no devices")
        if int(campaign["window_minutes"]) <= 0:
            raise errors.RefusalError("campaign_no_window", "campaign states no patch window")
        return engine.transition("patch_campaign", campaign_id, "running", actor)


def complete_campaign(
    engine: engine.Engine, campaign_id: str, devices_patched: int, actor: str
) -> store.Row:
    """Complete a running campaign, recording the patched count exactly."""
    validation.require_non_negative("devices_patched", devices_patched)
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        campaign = workflow.fetch_in_state(
            engine, "patch_campaign", campaign_id, "running", "campaign_not_running"
        )
        if devices_patched > int(campaign["devices_total"]):
            raise errors.RefusalError(
                "patched_exceeds_total", "patched count exceeds devices in scope"
            )
        engine.update(
            "patch_campaign",
            campaign_id,
            {"devices_patched": str(devices_patched)},
            actor,
        )
        target = "completed" if devices_patched == int(campaign["devices_total"]) else "failed"
        return engine.transition("patch_campaign", campaign_id, target, actor)


def complete_access_review(
    engine: engine.Engine,
    review_id: str,
    accounts_reviewed: int,
    accounts_revoked: int,
    actor: str,
) -> store.Row:
    """Complete an access review with reviewed and revoked counts."""
    validation.require_non_negative_fields(
        accounts_reviewed=accounts_reviewed, accounts_revoked=accounts_revoked
    )
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        workflow.fetch_in_state(
            engine, "access_review", review_id, "in_progress", "review_not_in_progress"
        )
        if accounts_reviewed <= 0:
            raise errors.RefusalError("review_no_accounts", "review examined no accounts")
        if accounts_revoked > accounts_reviewed:
            raise errors.RefusalError(
                "revoked_exceeds_reviewed", "revoked count exceeds accounts reviewed"
            )
        engine.update(
            "access_review",
            review_id,
            {
                "accounts_reviewed": str(accounts_reviewed),
                "accounts_revoked": str(accounts_revoked),
            },
            actor,
        )
        return engine.transition("access_review", review_id, "completed", actor)


def approve_vendor_risk(engine: engine.Engine, assessment_id: str, actor: str) -> store.Row:
    """Approve a vendor assessment whose tier matches its score."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        assessment = workflow.fetch_in_state(
            engine,
            "vendor_risk_assessment",
            assessment_id,
            "draft",
            "assessment_not_draft",
        )
        expected = tier_for_score(int(assessment["score_bp"]))
        if str(assessment["tier"]) != expected:
            raise errors.RefusalError(
                "vendor_tier_mismatch",
                f"score earns tier {expected}, not {assessment['tier']}",
            )
        if str(assessment["next_due_on"]) <= str(assessment["assessed_on"]):
            raise errors.RefusalError(
                "assessment_due_inverted", "next assessment falls due before this one"
            )
        return engine.transition("vendor_risk_assessment", assessment_id, "approved", actor)
