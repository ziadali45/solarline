"""Round-seven cross-record invariants, re-read in the write lock.

One live lease per parcel at a site, one open rent review per
lease, and an easement kind held once per beneficiary at a site:
the duplicates that would double-count rent or corridor rights.
"""

from __future__ import annotations

from solarline import declarations, engine, errors, store


def _single_live_lease_per_parcel(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM land_lease WHERE site_id = ? AND parcel_ref = ? "
        "AND state IN ('draft', 'active', 'break_served') AND id != ? LIMIT 1",
        (row["site_id"], row["parcel_ref"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_live_lease",
            f"parcel already held by live lease {clash['id']}",
        )


def _single_open_review_per_lease(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM rent_review WHERE lease_id = ? "
        "AND state IN ('scheduled', 'proposed', 'agreed') AND id != ? LIMIT 1",
        (row["lease_id"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_open_review",
            f"lease already has open rent review {clash['id']}",
        )


def _easement_kind_once_per_beneficiary(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM easement WHERE site_id = ? AND beneficiary = ? "
        "AND kind = ? AND state != 'lapsed' AND id != ? LIMIT 1",
        (row["site_id"], row["beneficiary"], row["kind"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_easement",
            f"beneficiary already holds a {row['kind']} easement {clash['id']}",
        )


def register(catalog: engine.Catalog) -> None:
    catalog.on_create("land_lease", _single_live_lease_per_parcel)
    catalog.on_create("rent_review", _single_open_review_per_lease)
    catalog.on_create("easement", _easement_kind_once_per_beneficiary)
