"""
Energy trading workflows: Power sold is power settled: PPAs, imbalance, guarantees of
origin and capacity bids reconcile to the meter.
"""

from __future__ import annotations

from solarline import workflow

activate_ppa = workflow.gate(
    "commercial.manage",
    "power_purchase_agreement",
    "signed",
    "active",
    lambda row: str(row["ends_on"]) <= str(row["starts_on"]) or int(row["annual_mwh"]) <= 0,
    "ppa_terms_invalid",
    "PPA ends before it starts or states no volume",
)

settle_imbalance = workflow.gate(
    "finance.manage",
    "imbalance_settlement",
    "calculated",
    "settled",
    lambda row: int(row["delivered_mwh"]) > int(row["contracted_mwh"]) * 2,
    "imbalance_implausible",
    "delivered volume double the contracted volume",
)

issue_guarantee_of_origin = workflow.gate(
    "commercial.manage",
    "guarantee_of_origin",
    "applied",
    "issued",
    lambda row: str(row["expires_on"]) <= str(row["issued_on"]) or int(row["mwh"]) <= 0,
    "guarantee_terms_invalid",
    "guarantee expires before issue or states no volume",
)

submit_capacity_bid = workflow.gate(
    "commercial.manage",
    "capacity_bid",
    "draft",
    "submitted",
    lambda row: int(row["bid_kw"]) > int(row["available_kw"]),
    "capacity_bid_over_available",
    "bid exceeds available capacity",
)
