"""
Customer care workflows: Complaints, satisfaction, escalations and service credits are
tracked to closure, not inbox memory.
"""

from __future__ import annotations

from solarline import workflow

resolve_complaint = workflow.gate(
    "commercial.manage",
    "complaint_case",
    "investigating",
    "resolved",
    lambda row: str(row["due_on"]) < str(row["opened_on"]),
    "complaint_dates_unordered",
    "complaint due before it opened",
)

report_satisfaction = workflow.gate(
    "commercial.manage",
    "satisfaction_survey",
    "answered",
    "reported",
    lambda row: int(row["score"]) > 10 or int(row["responses"]) > int(row["invited"]),
    "satisfaction_implausible",
    "score over ten or more responses than invited",
)

close_escalation = workflow.gate(
    "commercial.manage",
    "escalation_record",
    "in_progress",
    "closed",
    lambda row: int(row["level"]) < 1 or int(row["level"]) > 3,
    "escalation_level_invalid",
    "escalation level outside one to three",
)

issue_service_credit = workflow.gate(
    "finance.manage",
    "service_credit_note",
    "draft",
    "issued",
    lambda row: int(row["amount_cents"]) > int(row["invoice_total_cents"]),
    "credit_over_invoice",
    "service credit exceeds the invoice it credits",
)
