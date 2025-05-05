"""Round-five cross-record invariants: community and charging.

Each rule re-reads inside the write transaction.  A member bill must
belong to the community its period allocated, a customer holds one
live membership per community, a charge point code is unique at its
site, and a session completes only with energy delivered.
"""

from __future__ import annotations

from solarline import declarations, engine, errors, store


def _bill_community_matches(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    member = store.fetch("community_member", str(row["member_id"]))
    period = store.fetch("allocation_period", str(row["period_id"]))
    if member is None or period is None:
        return
    if str(member["community_id"]) != str(period["community_id"]):
        raise errors.RefusalError(
            "bill_community_mismatch",
            "member bill period belongs to a different community",
        )


def register(catalog: engine.Catalog) -> None:
    catalog.on_create("member_bill", _bill_community_matches)
    catalog.unique_on_create(
        "community_member",
        ("community_id", "customer_id"),
        ("applicant", "active", "suspended"),
        "duplicate_membership",
        "customer already holds membership {id} in this community",
    )
    catalog.unique_on_create(
        "charge_point",
        ("site_id", "code"),
        None,
        "duplicate_charge_point_code",
        "code {code} already used at this site by {id}",
    )
    catalog.on_transition(
        "charging_session",
        "completed",
        catalog.positive_hook(
            "energy_wh", "session_without_energy", "a completed session delivered some energy"
        ),
    )
    catalog.on_transition(
        "allocation_period",
        "allocated",
        catalog.cap_hook(
            "allocated_wh",
            "generated_wh",
            "allocation_exceeds_generation",
            "allocated energy exceeds generated energy",
        ),
    )
