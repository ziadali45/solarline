"""Tariff workflows: plan activation, optimisation and commitments.

One active plan per customer: activating a plan supersedes the
previous active plan in the same transaction.  An optimisation run
issues only when its optimised cost beats the stated baseline, and
a savings commitment is judged met or missed against the figure
committed, with the measured figure recorded either way.
"""

from __future__ import annotations

from solarline import audit, errors, permissions, validation
from solarline.engine import Engine
from solarline.store import Row


def activate_plan(engine: Engine, plan_id: str, actor: str) -> Row:
    """Activate a draft plan, superseding the customer's active plan.

    The plan must carry at least one active priced period; a plan
    with no prices cannot become the customer's live tariff.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        plan = engine.store.fetch_required("tariff_plan", plan_id)
        if plan["state"] != "draft":
            raise errors.RefusalError("plan_not_draft", f"plan {plan_id} is {plan['state']}")
        if str(plan["valid_until"]) < str(plan["valid_from"]):
            raise errors.RefusalError("plan_period_inverted", "plan ends before it starts")
        periods = engine.store.query(
            "SELECT id FROM tariff_period WHERE plan_id = ? AND state = 'active'",
            (plan_id,),
        )
        if not periods:
            raise errors.RefusalError("plan_without_periods", "plan has no active priced period")
        previous = engine.store.query(
            "SELECT id FROM tariff_plan WHERE customer_id = ? AND state = 'active' AND id != ?",
            (str(plan["customer_id"]), plan_id),
        )
        for row in previous:
            engine.transition("tariff_plan", str(row["id"]), "superseded", actor)
        return engine.transition("tariff_plan", plan_id, "active", actor)


def issue_run(engine: Engine, run_id: str, actor: str) -> Row:
    """Issue a draft optimisation run that beats its baseline."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "engineering.manage")
    with engine.store.transaction():
        run = engine.store.fetch_required("optimisation_run", run_id)
        if run["state"] != "draft":
            raise errors.RefusalError("run_not_draft", f"run {run_id} is {run['state']}")
        if str(run["period_end"]) < str(run["period_start"]):
            raise errors.RefusalError("run_period_inverted", "run ends before it starts")
        saving = int(run["baseline_cost_cents"]) - int(run["optimised_cost_cents"])
        if saving <= 0:
            raise errors.RefusalError(
                "run_no_saving",
                f"optimised cost does not beat baseline by {saving} cents",
            )
        return engine.transition("optimisation_run", run_id, "issued", actor)


def commit_saving(
    engine: Engine,
    run_id: str,
    commitment_id: str,
    committed_saving_cents: int,
    confidence_bp: int,
    committed_on: str,
    actor: str,
) -> Row:
    """Commit to a saving figure against an issued or accepted run.

    The committed figure may not exceed the run's modelled saving:
    promising more than the model found is refused, not recorded.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    validation.require_non_negative("committed_saving_cents", committed_saving_cents)
    validation.require_bp("confidence_bp", confidence_bp)
    day = validation.parse_date("committed_on", committed_on)
    with engine.store.transaction():
        run = engine.store.fetch_required("optimisation_run", run_id)
        if run["state"] not in ("issued", "accepted"):
            raise errors.RefusalError("run_not_issued", f"run {run_id} is {run['state']}")
        modelled = int(run["baseline_cost_cents"]) - int(run["optimised_cost_cents"])
        if committed_saving_cents > modelled:
            raise errors.RefusalError(
                "commitment_exceeds_model",
                f"committed {committed_saving_cents} exceeds modelled {modelled} cents",
            )
        site = engine.store.fetch_required("site", str(run["site_id"]))
        return engine.create(
            "savings_commitment",
            commitment_id,
            {
                "run_id": run_id,
                "customer_id": str(site["customer_id"]),
                "committed_saving_cents": validation.format_cents(committed_saving_cents),
                "confidence_bp": str(confidence_bp),
                "committed_on": day,
            },
            actor,
        )


def measure_commitment(
    engine: Engine,
    commitment_id: str,
    measured_saving_cents: int,
    measured_on: str,
    actor: str,
) -> Row:
    """Record the measured saving and judge the commitment met/missed."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    validation.require_non_negative("measured_saving_cents", measured_saving_cents)
    day = validation.parse_date("measured_on", measured_on)
    with engine.store.transaction():
        commitment = engine.store.fetch_required("savings_commitment", commitment_id)
        if commitment["state"] != "committed":
            raise errors.RefusalError(
                "commitment_not_open",
                f"commitment {commitment_id} is {commitment['state']}",
            )
        engine.update(
            "savings_commitment",
            commitment_id,
            {
                "measured_saving_cents": validation.format_cents(measured_saving_cents),
                "measured_on": day,
            },
            actor,
        )
        engine.transition("savings_commitment", commitment_id, "measured", actor)
        outcome = (
            "met"
            if measured_saving_cents >= int(commitment["committed_saving_cents"])
            else "missed"
        )
        return engine.transition("savings_commitment", commitment_id, outcome, actor)
