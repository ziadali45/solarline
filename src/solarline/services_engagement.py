"""
Community engagement workflows: Consultation, benefit funds, objections and neighbour
notice keep planning consent durable.
"""

from __future__ import annotations

from solarline import workflow

close_consultation = workflow.gate(
    "commercial.manage",
    "stakeholder_consultation",
    "open",
    "closed",
    lambda row: str(row["closes_on"]) <= str(row["opened_on"]) or int(row["support_bp"]) > 10000,
    "consultation_terms_invalid",
    "consultation closes before opening or support over whole",
)

disburse_benefit_fund = workflow.gate(
    "commercial.manage",
    "community_benefit_fund",
    "established",
    "disbursing",
    lambda row: int(row["disbursed_cents"]) > int(row["annual_cents"]),
    "benefit_over_fund",
    "disbursed amount exceeds annual fund",
)

respond_to_objection = workflow.gate(
    "commercial.manage",
    "planning_objection",
    "received",
    "responded",
    lambda row: str(row["response_due_on"]) < str(row["received_on"]),
    "objection_dates_unordered",
    "response due before objection received",
)

send_neighbour_notification = workflow.gate(
    "commercial.manage",
    "neighbour_notification",
    "draft",
    "sent",
    lambda row: int(row["households"]) <= 0 or int(row["radius_m"]) <= 0,
    "notification_empty",
    "notification reaches no households or no radius",
)
