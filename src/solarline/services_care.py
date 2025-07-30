"""
Customer care workflows: Complaints, satisfaction, escalations and service credits are
tracked to closure, not inbox memory.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def resolve_complaint(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a complaint case to resolved when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "commercial.manage",
        "complaint_case",
        record_id,
        "investigating",
        "resolved",
        lambda row: str(row["due_on"]) < str(row["opened_on"]),
        "complaint_dates_unordered",
        "complaint due before it opened",
    )


def report_satisfaction(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a satisfaction survey to reported when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "commercial.manage",
        "satisfaction_survey",
        record_id,
        "answered",
        "reported",
        lambda row: int(row["score"]) > 10 or int(row["responses"]) > int(row["invited"]),
        "satisfaction_implausible",
        "score over ten or more responses than invited",
    )


def close_escalation(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a escalation record to closed when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "commercial.manage",
        "escalation_record",
        record_id,
        "in_progress",
        "closed",
        lambda row: int(row["level"]) < 1 or int(row["level"]) > 3,
        "escalation_level_invalid",
        "escalation level outside one to three",
    )


def issue_service_credit(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a service credit note to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "finance.manage",
        "service_credit_note",
        record_id,
        "draft",
        "issued",
        lambda row: int(row["amount_cents"]) > int(row["invoice_total_cents"]),
        "credit_over_invoice",
        "service credit exceeds the invoice it credits",
    )
