"""
Customer care workflows: Complaints, satisfaction, escalations and service credits are
tracked to closure, not inbox memory.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def resolve_complaint(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a complaint case to resolved when its stated terms hold."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "complaint_case", record_id, "investigating", "complaint_case_not_investigating"
        )
        if str(row["due_on"]) < str(row["opened_on"]):
            raise errors.RefusalError("complaint_dates_unordered", "complaint due before it opened")
        return engine.transition("complaint_case", record_id, "resolved", actor)


def report_satisfaction(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a satisfaction survey to reported when its stated terms hold."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "satisfaction_survey", record_id, "answered", "satisfaction_survey_not_answered"
        )
        if int(row["score"]) > 10 or int(row["responses"]) > int(row["invited"]):
            raise errors.RefusalError(
                "satisfaction_implausible", "score over ten or more responses than invited"
            )
        return engine.transition("satisfaction_survey", record_id, "reported", actor)


def close_escalation(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a escalation record to closed when its stated terms hold."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "escalation_record",
            record_id,
            "in_progress",
            "escalation_record_not_in_progress",
        )
        if int(row["level"]) < 1 or int(row["level"]) > 3:
            raise errors.RefusalError(
                "escalation_level_invalid", "escalation level outside one to three"
            )
        return engine.transition("escalation_record", record_id, "closed", actor)


def issue_service_credit(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a service credit note to issued when its stated terms hold."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "service_credit_note", record_id, "draft", "service_credit_note_not_draft"
        )
        if int(row["amount_cents"]) > int(row["invoice_total_cents"]):
            raise errors.RefusalError(
                "credit_over_invoice", "service credit exceeds the invoice it credits"
            )
        return engine.transition("service_credit_note", record_id, "issued", actor)
