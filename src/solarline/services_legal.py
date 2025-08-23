"""
Legal matters workflows: Disputes, settlements, limitation deadlines and formal notices
are diarised before rights expire.
"""

from __future__ import annotations

from solarline import workflow

settle_dispute = workflow.gate(
    "commercial.manage",
    "contract_dispute",
    "negotiating",
    "settled",
    lambda row: int(row["amount_cents"]) <= 0,
    "dispute_amount_invalid",
    "settlement states no amount in dispute",
)

sign_settlement = workflow.gate(
    "commercial.manage",
    "settlement_agreement",
    "draft",
    "signed",
    lambda row: (
        int(row["settlement_cents"]) > int(row["claimed_cents"]) or int(row["instalments"]) <= 0
    ),
    "settlement_terms_invalid",
    "settlement over claim or no instalments",
)

protect_limitation = workflow.gate(
    "commercial.manage",
    "limitation_deadline",
    "tracked",
    "protected",
    lambda row: str(row["expires_on"]) <= str(row["accrued_on"]),
    "limitation_dates_unordered",
    "limitation expires before the claim accrued",
)

serve_legal_notice = workflow.gate(
    "commercial.manage",
    "legal_notice",
    "draft",
    "served",
    lambda row: str(row["cure_by_on"]) <= str(row["served_on"]) or int(row["cure_days"]) <= 0,
    "notice_terms_invalid",
    "cure day before service or no cure period",
)
