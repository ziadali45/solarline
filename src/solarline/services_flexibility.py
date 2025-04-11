"""Flexibility workflows: compliance, delivery and settlement.

Curtailment compliance is judged against the export cap, a
flexibility offer delivers only the energy its capacity and
duration state, and balancing settlement follows delivered
energy at the stated price, never the instructed figure alone.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow

DELIVERY_TOLERANCE_BP = 500


def delivery_bp(instructed_wh: int, delivered_wh: int) -> int | None:
    """Delivered share of instructed energy in basis points."""
    validation.require_non_negative_fields(instructed_wh=instructed_wh, delivered_wh=delivered_wh)
    return validation.ratio_bp("delivered", delivered_wh, "instructed", instructed_wh)


def comply_curtailment(
    engine: engine.Engine, instruction_id: str, peak_export_w: int, actor: str
) -> store.Row:
    """Close an instruction complied or breached by peak export."""
    validation.require_non_negative("peak_export_w", peak_export_w)
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        instruction = workflow.fetch_in_state(
            engine,
            "curtailment_instruction",
            instruction_id,
            "acknowledged",
            "instruction_not_acknowledged",
        )
        target = "complied" if peak_export_w <= int(instruction["export_cap_w"]) else "breached"
        return engine.transition("curtailment_instruction", instruction_id, target, actor)


def submit_flexibility_offer(engine: engine.Engine, offer_id: str, actor: str) -> store.Row:
    """Submit an offer stating real capacity, price and duration."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        offer = workflow.fetch_in_state(
            engine, "flexibility_offer", offer_id, "draft", "offer_not_draft"
        )
        if (
            int(offer["capacity_w"]) <= 0
            or int(offer["duration_minutes"]) <= 0
            or int(offer["price_cents_per_mwh"]) <= 0
        ):
            raise errors.RefusalError(
                "offer_incomplete", "offer states no capacity, duration or price"
            )
        return engine.transition("flexibility_offer", offer_id, "submitted", actor)


def offer_energy_wh(capacity_w: int, duration_minutes: int) -> int:
    """Energy an offer delivers at full capacity, whole watt-hours."""
    validation.require_non_negative_fields(capacity_w=capacity_w, duration_minutes=duration_minutes)
    return capacity_w * duration_minutes // 60


def settle_balancing_action(engine: engine.Engine, action_id: str, actor: str) -> store.Row:
    """Settle a delivered action inside delivery tolerance."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        action = workflow.fetch_in_state(
            engine, "balancing_action", action_id, "delivered", "action_not_delivered"
        )
        share = delivery_bp(int(action["instructed_wh"]), int(action["delivered_wh"]))
        if share is None or share < 10_000 - DELIVERY_TOLERANCE_BP:
            raise errors.RefusalError(
                "delivery_outside_tolerance",
                f"delivered {share}bp of instructed energy",
            )
        if int(action["settlement_cents"]) <= 0:
            raise errors.RefusalError("settlement_missing", "balancing action states no settlement")
        return engine.transition("balancing_action", action_id, "settled", actor)


def activate_export_limit(engine: engine.Engine, limit_id: str, actor: str) -> store.Row:
    """Activate an export limit inside its own effective window."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        limit = workflow.fetch_in_state(
            engine, "export_limit", limit_id, "proposed", "limit_not_proposed"
        )
        if str(limit["effective_until"]) <= str(limit["effective_from"]):
            raise errors.RefusalError("limit_window_inverted", "export limit ends before it starts")
        if int(limit["limit_w"]) <= 0:
            raise errors.RefusalError("limit_zero", "export limit states no watts")
        return engine.transition("export_limit", limit_id, "active", actor)


def activate_ancillary_contract(engine: engine.Engine, contract_id: str, actor: str) -> store.Row:
    """Activate an ancillary contract stating capacity and price."""
    with workflow.guarded(engine, actor, "commercial.manage") as actor:
        contract = workflow.fetch_in_state(
            engine, "ancillary_contract", contract_id, "draft", "contract_not_draft"
        )
        if str(contract["ends_on"]) <= str(contract["starts_on"]):
            raise errors.RefusalError(
                "contract_dates_unordered", "ancillary contract ends before it starts"
            )
        if int(contract["capacity_w"]) <= 0:
            raise errors.RefusalError("contract_no_capacity", "contract states no capacity")
        return engine.transition("ancillary_contract", contract_id, "active", actor)
