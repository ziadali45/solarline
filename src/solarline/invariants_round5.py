"""Round-five cross-record invariants: community and charging.

Each rule re-reads inside the write transaction.  A member bill must
belong to the community its period allocated, a customer holds one
live membership per community, a charge point code is unique at its
site, and a session completes only with energy delivered.
"""

from __future__ import annotations

from solarline import declarations, errors, store
from solarline.engine import Catalog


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


def _single_live_membership(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM community_member WHERE community_id = ? AND customer_id = ? "
        "AND state IN ('applicant', 'active', 'suspended') AND id != ? LIMIT 1",
        (row["community_id"], row["customer_id"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_membership",
            f"customer already holds membership {clash['id']} in this community",
        )


def _charge_point_code_unique_at_site(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM charge_point WHERE site_id = ? AND code = ? AND id != ? LIMIT 1",
        (row["site_id"], row["code"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_charge_point_code",
            f"code {row['code']} already used at this site by {clash['id']}",
        )


def _session_completion_delivers_energy(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    if int(row["energy_wh"]) <= 0:
        raise errors.RefusalError(
            "session_without_energy", "a completed session delivered some energy"
        )


def _allocation_within_generation(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    if int(row["allocated_wh"]) > int(row["generated_wh"]):
        raise errors.RefusalError(
            "allocation_exceeds_generation",
            "allocated energy exceeds generated energy",
        )


def register(catalog: Catalog) -> None:
    catalog.on_create("member_bill", _bill_community_matches)
    catalog.on_create("community_member", _single_live_membership)
    catalog.on_create("charge_point", _charge_point_code_unique_at_site)
    catalog.on_transition("charging_session", "completed", _session_completion_delivers_energy)
    catalog.on_transition("allocation_period", "allocated", _allocation_within_generation)
