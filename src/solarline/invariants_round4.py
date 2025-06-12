"""Round-four cross-record invariants: CRM, assets and tariff.

Each rule re-reads inside the write transaction.  A converted lead
must already have its opportunity, a transfer cannot target its
origin, tariff windows cannot overlap inside one plan, and a
commitment cannot promise more than its run modelled -- enforced
at create time, not only in the workflow services.
"""

from __future__ import annotations

from solarline import declarations, engine, errors, store


def _converted_lead_has_opportunity(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    found = store.query_one("SELECT id FROM opportunity WHERE lead_id = ? LIMIT 1", (row["id"],))
    if found is None:
        raise errors.RefusalError(
            "converted_without_opportunity",
            "a lead converts only once an opportunity exists for it",
        )


def _tariff_window_no_overlap(*, activating: bool = False) -> engine.Hook:
    def hook(store: store.Store, entity: declarations.Entity, row: store.Row, actor: str) -> None:
        # Overlap is judged against active periods; draft periods may
        # be staged freely before they go live.
        if not activating and row["state"] != "active":
            return
        _check_tariff_overlap(store, row)

    return hook


def _check_tariff_overlap(store: store.Store, row: store.Row) -> None:
    clash = store.query_one(
        "SELECT id FROM tariff_period WHERE plan_id = ? AND state = 'active' "
        "AND id != ? AND starts_minute < ? AND ends_minute > ? LIMIT 1",
        (row["plan_id"], row["id"], row["ends_minute"], row["starts_minute"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "tariff_window_overlap", f"window overlaps active period {clash['id']}"
        )


def _commitment_within_model(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    run = store.fetch("optimisation_run", str(row["run_id"]))
    if run is None:
        return
    modelled = int(run["baseline_cost_cents"]) - int(run["optimised_cost_cents"])
    if int(row["committed_saving_cents"]) > modelled:
        raise errors.RefusalError(
            "commitment_exceeds_model",
            f"committed {row['committed_saving_cents']} exceeds modelled {modelled} cents",
        )


def _opportunity_customer_matches_lead(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    lead = store.fetch("lead", str(row["lead_id"]))
    if lead is None or lead["customer_id"] is None:
        return
    if str(lead["customer_id"]) != str(row["customer_id"]):
        raise errors.RefusalError(
            "opportunity_customer_mismatch",
            "opportunity customer differs from the lead's linked customer",
        )


def register(catalog: engine.Catalog) -> None:
    catalog.on_transition("lead", "converted", _converted_lead_has_opportunity)
    catalog.on_create(
        "campaign",
        catalog.ordered_hook(
            "starts_on",
            "ends_on",
            "campaign_period_inverted",
            "campaign ends before it starts",
            allow_equal=True,
        ),
    )
    catalog.on_create(
        "campaign",
        catalog.cap_hook(
            "spent_cents",
            "budget_cents",
            "campaign_budget_exceeded",
            "campaign spend exceeds its budget",
        ),
    )
    catalog.on_transition(
        "asset_transfer",
        "in_transit",
        catalog.differ_hook(
            "from_site_id",
            "to_site_id",
            "transfer_same_site",
            "transfer destination is the origin site",
        ),
    )
    catalog.on_create(
        "tariff_period",
        catalog.ordered_hook(
            "starts_minute",
            "ends_minute",
            "tariff_window_inverted",
            "tariff window ends before it starts",
        ),
    )
    catalog.on_create("tariff_period", _tariff_window_no_overlap())
    catalog.on_transition("tariff_period", "active", _tariff_window_no_overlap(activating=True))
    catalog.on_create("savings_commitment", _commitment_within_model)
    catalog.on_create("opportunity", _opportunity_customer_matches_lead)
