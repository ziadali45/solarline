"""Land workflows: lease activation, break service, rent reviews.

A lease activates only with a real rent over a real period, a break
notice can only be served against a stated break day, and a rent
review changes the lease rent in the same transaction that applies
it, so the book never shows an applied review beside the old rent.
A reinstatement bond is released only once no live lease remains
on the site it protects.
"""

from __future__ import annotations

from solarline import audit, engine, errors, permissions, store, validation


def activate_lease(engine: engine.Engine, lease_id: str, actor: str) -> store.Row:
    """Activate a draft lease with positive rent and a sound period."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        lease = engine.store.fetch_required("land_lease", lease_id)
        if lease["state"] != "draft":
            raise errors.RefusalError(
                "lease_not_draft", f"land lease {lease_id} is {lease['state']}"
            )
        if int(lease["annual_rent_cents"]) <= 0:
            raise errors.RefusalError("lease_rent_missing", "annual rent must be positive")
        if str(lease["ends_on"]) <= str(lease["starts_on"]):
            raise errors.RefusalError("lease_period_inverted", "lease ends before it starts")
        break_on = lease["break_on"]
        if break_on is not None and not (
            str(lease["starts_on"]) < str(break_on) < str(lease["ends_on"])
        ):
            raise errors.RefusalError(
                "lease_break_outside_term", "break day must fall inside the lease term"
            )
        return engine.transition("land_lease", lease_id, "active", actor)


def serve_break(engine: engine.Engine, lease_id: str, served_on: str, actor: str) -> store.Row:
    """Serve the break notice on an active lease before its break day."""
    actor = audit.require_actor(actor)
    day = validation.parse_date("served_on", served_on)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        lease = engine.store.fetch_required("land_lease", lease_id)
        if lease["state"] != "active":
            raise errors.RefusalError(
                "lease_not_active", f"land lease {lease_id} is {lease['state']}"
            )
        if lease["break_on"] is None:
            raise errors.RefusalError("lease_has_no_break", "lease states no break day")
        if day >= str(lease["break_on"]):
            raise errors.RefusalError(
                "break_notice_late", f"break day {lease['break_on']} has passed"
            )
        return engine.transition("land_lease", lease_id, "break_served", actor)


def propose_rent_review(engine: engine.Engine, review_id: str, actor: str) -> store.Row:
    """Propose a scheduled review whose current rent matches the lease."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        review = engine.store.fetch_required("rent_review", review_id)
        if review["state"] != "scheduled":
            raise errors.RefusalError(
                "review_not_scheduled", f"rent review {review_id} is {review['state']}"
            )
        lease = engine.store.fetch_required("land_lease", str(review["lease_id"]))
        if lease["state"] not in ("active", "break_served"):
            raise errors.RefusalError(
                "lease_not_live", f"land lease {lease['id']} is {lease['state']}"
            )
        if int(review["current_rent_cents"]) != int(lease["annual_rent_cents"]):
            raise errors.RefusalError(
                "review_rent_stale",
                "review current rent does not match the lease rent",
            )
        return engine.transition("rent_review", review_id, "proposed", actor)


def agree_rent_review(
    engine: engine.Engine, review_id: str, agreed_rent_cents: int, actor: str
) -> store.Row:
    """Record the agreed rent on a proposed review."""
    actor = audit.require_actor(actor)
    validation.require_positive("agreed_rent_cents", agreed_rent_cents)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        review = engine.store.fetch_required("rent_review", review_id)
        if review["state"] != "proposed":
            raise errors.RefusalError(
                "review_not_proposed", f"rent review {review_id} is {review['state']}"
            )
        engine.update(
            "rent_review",
            review_id,
            {"agreed_rent_cents": validation.format_cents(agreed_rent_cents)},
            actor,
        )
        return engine.transition("rent_review", review_id, "agreed", actor)


def apply_rent_review(engine: engine.Engine, review_id: str, actor: str) -> store.Row:
    """Apply an agreed review, moving the lease rent in one transaction."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        review = engine.store.fetch_required("rent_review", review_id)
        if review["state"] != "agreed":
            raise errors.RefusalError(
                "review_not_agreed", f"rent review {review_id} is {review['state']}"
            )
        if review["agreed_rent_cents"] is None:
            raise errors.RefusalError("review_rent_missing", "agreed rent is not recorded")
        engine.update(
            "land_lease",
            str(review["lease_id"]),
            {"annual_rent_cents": validation.format_cents(int(review["agreed_rent_cents"]))},
            actor,
        )
        return engine.transition("rent_review", review_id, "applied", actor)


def register_easement(engine: engine.Engine, easement_id: str, actor: str) -> store.Row:
    """Register a granted easement that states a real corridor width."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        easement = engine.store.fetch_required("easement", easement_id)
        if easement["state"] != "granted":
            raise errors.RefusalError(
                "easement_not_granted", f"easement {easement_id} is {easement['state']}"
            )
        if int(easement["width_mm"]) <= 0:
            raise errors.RefusalError("easement_width_missing", "corridor width must be positive")
        return engine.transition("easement", easement_id, "registered", actor)


def activate_bond(engine: engine.Engine, bond_id: str, actor: str) -> store.Row:
    """Activate an arranged bond with a positive amount and sound period."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        bond = engine.store.fetch_required("reinstatement_bond", bond_id)
        if bond["state"] != "arranged":
            raise errors.RefusalError(
                "bond_not_arranged", f"reinstatement bond {bond_id} is {bond['state']}"
            )
        if int(bond["amount_cents"]) <= 0:
            raise errors.RefusalError("bond_amount_missing", "bond amount must be positive")
        if str(bond["expires_on"]) <= str(bond["issued_on"]):
            raise errors.RefusalError("bond_period_inverted", "bond expires before it is issued")
        return engine.transition("reinstatement_bond", bond_id, "active", actor)


def release_bond(engine: engine.Engine, bond_id: str, actor: str) -> store.Row:
    """Release an active bond once no live lease remains on its site."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        bond = engine.store.fetch_required("reinstatement_bond", bond_id)
        if bond["state"] != "active":
            raise errors.RefusalError(
                "bond_not_active", f"reinstatement bond {bond_id} is {bond['state']}"
            )
        live = engine.store.query_one(
            "SELECT id FROM land_lease WHERE site_id = ? "
            "AND state IN ('draft', 'active', 'break_served') LIMIT 1",
            (bond["site_id"],),
        )
        if live is not None:
            raise errors.RefusalError(
                "lease_still_live", f"land lease {live['id']} is still live on this site"
            )
        return engine.transition("reinstatement_bond", bond_id, "released", actor)
