"""
Energy trading workflows: Power sold is power settled: PPAs, imbalance, guarantees of
origin and capacity bids reconcile to the meter.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def activate_ppa(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a power purchase agreement to active when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "commercial.manage",
        "power_purchase_agreement",
        record_id,
        "signed",
        "active",
        lambda row: str(row["ends_on"]) <= str(row["starts_on"]) or int(row["annual_mwh"]) <= 0,
        "ppa_terms_invalid",
        "PPA ends before it starts or states no volume",
    )


def settle_imbalance(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a imbalance settlement to settled when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "finance.manage",
        "imbalance_settlement",
        record_id,
        "calculated",
        "settled",
        lambda row: int(row["delivered_mwh"]) > int(row["contracted_mwh"]) * 2,
        "imbalance_implausible",
        "delivered volume double the contracted volume",
    )


def issue_guarantee_of_origin(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a guarantee of origin to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "commercial.manage",
        "guarantee_of_origin",
        record_id,
        "applied",
        "issued",
        lambda row: str(row["expires_on"]) <= str(row["issued_on"]) or int(row["mwh"]) <= 0,
        "guarantee_terms_invalid",
        "guarantee expires before issue or states no volume",
    )


def submit_capacity_bid(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a capacity bid to submitted when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "commercial.manage",
        "capacity_bid",
        record_id,
        "draft",
        "submitted",
        lambda row: int(row["bid_kw"]) > int(row["available_kw"]),
        "capacity_bid_over_available",
        "bid exceeds available capacity",
    )
