"""
Commercial operations workflows: Tender bids, framework agreements, rebate claims and
price reviews keep the commercial book disciplined.
"""

from __future__ import annotations

from solarline import workflow

submit_tender_bid = workflow.gate(
    "commercial.manage",
    "tender_bid",
    "draft",
    "submitted",
    lambda row: int(row["bid_cents"]) < int(row["floor_cents"]),
    "bid_below_floor",
    "bid submitted below stated floor price",
)

activate_framework = workflow.gate(
    "commercial.manage",
    "framework_agreement",
    "draft",
    "active",
    lambda row: int(row["committed_cents"]) > int(row["ceiling_cents"]),
    "framework_over_ceiling",
    "commitments exceed framework ceiling",
)

submit_rebate_claim = workflow.gate(
    "finance.manage",
    "rebate_claim",
    "draft",
    "submitted",
    lambda row: int(row["claimed_cents"]) > int(row["eligible_cents"]),
    "rebate_over_eligible",
    "rebate claimed above eligible spend",
)

agree_price_review = workflow.gate(
    "commercial.manage",
    "price_review",
    "proposed",
    "agreed",
    lambda row: int(row["increase_bp"]) > int(row["cap_bp"]),
    "price_increase_over_cap",
    "increase agreed above contractual cap",
)
