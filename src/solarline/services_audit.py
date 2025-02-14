"""Audit workflows: evidence-gated closure and obligation review.

A finding closes only when every corrective action is verified,
verification needs evidence and a verifier other than the owner,
and reviewing an obligation moves its next review day by the
stated interval in the same transaction.
"""

from __future__ import annotations

import datetime

from solarline import engine, errors, store, validation, workflow


def complete_audit_programme(engine: engine.Engine, programme_id: str, actor: str) -> store.Row:
    """Complete a programme with no major finding still open."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        workflow.fetch_in_state(
            engine, "audit_programme", programme_id, "in_progress", "programme_not_in_progress"
        )
        open_major = engine.store.query_one(
            "SELECT id FROM audit_finding WHERE programme_id = ? "
            "AND severity = 'major' AND state != 'closed' LIMIT 1",
            (programme_id,),
        )
        if open_major is not None:
            raise errors.RefusalError(
                "major_finding_open", f"major finding {open_major['id']} is still open"
            )
        return engine.transition("audit_programme", programme_id, "completed", actor)


def verify_corrective_action(engine: engine.Engine, action_id: str, actor: str) -> store.Row:
    """Verify a done action on evidence, never by its own owner."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        action = workflow.fetch_in_state(
            engine, "corrective_action", action_id, "done", "action_not_done"
        )
        if not str(action["evidence_ref"] or "").strip():
            raise errors.RefusalError("action_no_evidence", "corrective action states no evidence")
        if str(action["owner"]) == actor:
            raise errors.RefusalError(
                "action_self_verified", "the action owner cannot verify their own work"
            )
        return engine.transition("corrective_action", action_id, "verified", actor)


def close_audit_finding(engine: engine.Engine, finding_id: str, actor: str) -> store.Row:
    """Close a finding whose corrective actions are all verified."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        workflow.fetch_in_state(
            engine, "audit_finding", finding_id, "action_agreed", "finding_not_action_agreed"
        )
        counts = engine.store.aggregate(
            "SELECT COUNT(*) AS actions, "
            "SUM(CASE WHEN state = 'verified' THEN 1 ELSE 0 END) AS verified "
            "FROM corrective_action WHERE finding_id = ?",
            (finding_id,),
        )
        actions = int(counts.get("actions") or 0)
        verified = int(counts.get("verified") or 0)
        if actions == 0:
            raise errors.RefusalError("finding_no_action", "finding has no corrective action")
        if verified < actions:
            raise errors.RefusalError(
                "finding_actions_unverified",
                f"{actions - verified} corrective action(s) not verified",
            )
        return engine.transition("audit_finding", finding_id, "closed", actor)


def review_obligation(
    engine: engine.Engine, obligation_id: str, reviewed_on: str, actor: str
) -> store.Row:
    """Review an obligation and set its next review day by interval."""
    day = validation.parse_date("reviewed_on", reviewed_on)
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        obligation = workflow.fetch_in_state(
            engine, "compliance_obligation", obligation_id, "active", "obligation_not_active"
        )
        interval = int(obligation["review_interval_days"])
        next_review = (
            datetime.date.fromisoformat(day) + datetime.timedelta(days=interval)
        ).isoformat()
        return engine.update(
            "compliance_obligation", obligation_id, {"review_on": next_review}, actor
        )
