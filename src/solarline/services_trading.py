"""
Energy trading workflows: Power sold is power settled: PPAs, imbalance, guarantees of
origin and capacity bids reconcile to the meter.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def activate_ppa(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a power purchase agreement to active when its stated terms hold."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "power_purchase_agreement",
            record_id,
            "signed",
            "power_purchase_agreement_not_signed",
        )
        if str(row["ends_on"]) <= str(row["starts_on"]) or int(row["annual_mwh"]) <= 0:
            raise errors.RefusalError(
                "ppa_terms_invalid", "PPA ends before it starts or states no volume"
            )
        return engine.transition("power_purchase_agreement", record_id, "active", actor)


def settle_imbalance(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a imbalance settlement to settled when its stated terms hold."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "imbalance_settlement",
            record_id,
            "calculated",
            "imbalance_settlement_not_calculated",
        )
        if int(row["delivered_mwh"]) > int(row["contracted_mwh"]) * 2:
            raise errors.RefusalError(
                "imbalance_implausible", "delivered volume double the contracted volume"
            )
        return engine.transition("imbalance_settlement", record_id, "settled", actor)


def issue_guarantee_of_origin(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a guarantee of origin to issued when its stated terms hold."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "guarantee_of_origin", record_id, "applied", "guarantee_of_origin_not_applied"
        )
        if str(row["expires_on"]) <= str(row["issued_on"]) or int(row["mwh"]) <= 0:
            raise errors.RefusalError(
                "guarantee_terms_invalid", "guarantee expires before issue or states no volume"
            )
        return engine.transition("guarantee_of_origin", record_id, "issued", actor)


def submit_capacity_bid(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a capacity bid to submitted when its stated terms hold."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "capacity_bid", record_id, "draft", "capacity_bid_not_draft"
        )
        if int(row["bid_kw"]) > int(row["available_kw"]):
            raise errors.RefusalError(
                "capacity_bid_over_available", "bid exceeds available capacity"
            )
        return engine.transition("capacity_bid", record_id, "submitted", actor)
