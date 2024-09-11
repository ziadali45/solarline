"""Asset registry workflows: transfer, retirement and valuation.

A transfer completes only when the asset actually moves: the
installed asset's site changes in the same transaction.  A
retirement completes only against an approved proposal and removes
the asset.  A valuation issues once and supersedes the previous
issued valuation for the same asset, never leaving two live.
"""

from __future__ import annotations

from solarline import audit, engine, errors, permissions, store, validation


def complete_transfer(engine: engine.Engine, transfer_id: str, actor: str) -> store.Row:
    """Complete an in-transit transfer and move the asset's site."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        transfer = engine.store.fetch_required("asset_transfer", transfer_id)
        if transfer["state"] != "in_transit":
            raise errors.RefusalError(
                "transfer_not_in_transit", f"transfer {transfer_id} is {transfer['state']}"
            )
        if str(transfer["from_site_id"]) == str(transfer["to_site_id"]):
            raise errors.RefusalError(
                "transfer_same_site", "transfer destination is the origin site"
            )
        asset = engine.store.fetch_required("installed_asset", str(transfer["asset_id"]))
        if str(asset["site_id"]) != str(transfer["from_site_id"]):
            raise errors.RefusalError(
                "asset_not_at_origin",
                f"asset is at site {asset['site_id']}, not {transfer['from_site_id']}",
            )
        if asset["state"] in ("replaced", "removed"):
            raise errors.RefusalError("asset_not_live", f"asset is {asset['state']}")
        # site_id is readonly through the engine; a completed transfer
        # is the one legitimate move, guarded by the live-state and
        # origin checks above and audited here in the same transaction.
        engine.store.update_row(
            "installed_asset",
            str(asset["id"]),
            {"site_id": str(transfer["to_site_id"]), "updated_at": audit.now_iso()},
        )
        audit.record(
            engine.store,
            actor,
            "installed_asset",
            str(asset["id"]),
            "transfer",
            {"from_site_id": transfer["from_site_id"], "to_site_id": transfer["to_site_id"]},
        )
        return engine.transition("asset_transfer", transfer_id, "completed", actor)


def complete_retirement(engine: engine.Engine, retirement_id: str, actor: str) -> store.Row:
    """Complete an approved retirement and remove the asset."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        retirement = engine.store.fetch_required("asset_retirement", retirement_id)
        if retirement["state"] != "approved":
            raise errors.RefusalError(
                "retirement_not_approved",
                f"retirement {retirement_id} is {retirement['state']}",
            )
        asset = engine.store.fetch_required("installed_asset", str(retirement["asset_id"]))
        if asset["state"] == "removed":
            raise errors.RefusalError("asset_already_removed", "asset is already removed")
        if asset["state"] in ("installed", "faulty"):
            engine.transition("installed_asset", str(asset["id"]), "removed", actor)
        else:
            raise errors.RefusalError("asset_not_live", f"asset is {asset['state']}")
        return engine.transition("asset_retirement", retirement_id, "completed", actor)


def issue_valuation(engine: engine.Engine, valuation_id: str, actor: str) -> store.Row:
    """Issue a draft valuation, superseding the previous issued one."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        valuation = engine.store.fetch_required("asset_valuation", valuation_id)
        if valuation["state"] != "draft":
            raise errors.RefusalError(
                "valuation_not_draft", f"valuation {valuation_id} is {valuation['state']}"
            )
        previous = engine.store.query(
            "SELECT id FROM asset_valuation "
            "WHERE asset_id = ? AND state = 'issued' AND id != ? ORDER BY valued_on",
            (str(valuation["asset_id"]), valuation_id),
        )
        for row in previous:
            engine.transition("asset_valuation", str(row["id"]), "superseded", actor)
        return engine.transition("asset_valuation", valuation_id, "issued", actor)


def replace_component(
    engine: engine.Engine, component_id: str, replacement_id: str, actor: str
) -> store.Row:
    """Replace a failed or degraded component with a new record.

    The replacement inherits asset, kind and expected life from the
    old component; the old record ends replaced and frozen.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        component = engine.store.fetch_required("asset_component", component_id)
        if component["state"] not in ("degraded", "failed"):
            raise errors.RefusalError(
                "component_not_replaceable",
                f"component {component_id} is {component['state']}",
            )
        replacement = engine.create(
            "asset_component",
            replacement_id,
            {
                "asset_id": str(component["asset_id"]),
                "kind": str(component["kind"]),
                "installed_on": audit.now_iso()[:10],
                "expected_life_days": str(component["expected_life_days"]),
                "replacement_cost_cents": validation.format_cents(
                    int(component["replacement_cost_cents"])
                ),
            },
            actor,
        )
        engine.transition("asset_component", component_id, "replaced", actor)
    return replacement
