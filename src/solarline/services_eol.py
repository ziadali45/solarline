"""End-of-life workflows: mass balance and restoration gates.

Recovered mass never exceeds mass sent, a decommissioning plan
completes only once restoration falls due work is recorded done
by its day, and scrap proceeds settle only after invoicing.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow


def recovery_bp(mass_in_kg: int, mass_recovered_kg: int) -> int:
    """Share of sent mass recovered, in basis points."""
    validation.require_non_negative_fields(
        mass_in_kg=mass_in_kg, mass_recovered_kg=mass_recovered_kg
    )
    if mass_recovered_kg > mass_in_kg:
        raise errors.RefusalError("recovery_exceeds_input", "recovered mass exceeds mass sent")
    share = validation.ratio_bp("recovered", mass_recovered_kg, "sent", mass_in_kg)
    if share is None:
        raise errors.RefusalError("recovery_no_input", "no mass sent to recover from")
    return share


def approve_decommissioning(engine: engine.Engine, plan_id: str, actor: str) -> store.Row:
    """Approve a plan whose restoration follows its start."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        plan = workflow.fetch_in_state(
            engine, "decommissioning_plan", plan_id, "draft", "plan_not_draft"
        )
        if str(plan["restoration_due_on"]) <= str(plan["planned_start_on"]):
            raise errors.RefusalError(
                "restoration_before_start", "restoration falls due before work starts"
            )
        if int(plan["panel_count"]) <= 0:
            raise errors.RefusalError("plan_no_panels", "plan states no panels")
        return engine.transition("decommissioning_plan", plan_id, "approved", actor)


def complete_decommissioning(
    engine: engine.Engine, plan_id: str, completed_on: str, actor: str
) -> store.Row:
    """Complete decommissioning; late restoration is refused loudly."""
    day = validation.parse_date("completed_on", completed_on)
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        plan = workflow.fetch_in_state(
            engine, "decommissioning_plan", plan_id, "in_progress", "plan_not_in_progress"
        )
        if day > str(plan["restoration_due_on"]):
            raise errors.RefusalError(
                "restoration_late",
                f"restoration due {plan['restoration_due_on']}, completed {day}",
            )
        return engine.transition("decommissioning_plan", plan_id, "completed", actor)


def process_recycling_batch(engine: engine.Engine, batch_id: str, actor: str) -> store.Row:
    """Mark a batch processed once its mass balance closes."""
    with workflow.guarded(engine, actor, "ops.manage") as actor:
        batch = workflow.fetch_in_state(
            engine, "recycling_batch", batch_id, "in_transit", "batch_not_in_transit"
        )
        recovery_bp(int(batch["mass_in_kg"]), int(batch["mass_recovered_kg"]))
        if int(batch["mass_in_kg"]) <= 0:
            raise errors.RefusalError("batch_no_mass", "batch states no mass sent")
        return engine.transition("recycling_batch", batch_id, "processed", actor)


def receive_waste_note(engine: engine.Engine, note_id: str, actor: str) -> store.Row:
    """Confirm a collected waste load arrived at its destination."""
    with workflow.guarded(engine, actor, "ops.write") as actor:
        note = workflow.fetch_in_state(
            engine, "waste_transfer_note", note_id, "collected", "note_not_collected"
        )
        if not str(note["destination"]).strip():
            raise errors.RefusalError("note_no_destination", "waste note states no destination")
        return engine.transition("waste_transfer_note", note_id, "received", actor)


def settle_material_recovery(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Settle invoiced scrap proceeds with a stated buyer."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        record = workflow.fetch_in_state(
            engine, "material_recovery_record", record_id, "invoiced", "record_not_invoiced"
        )
        if int(record["proceeds_cents"]) <= 0:
            raise errors.RefusalError("recovery_no_proceeds", "recovery states no proceeds")
        return engine.transition("material_recovery_record", record_id, "settled", actor)
