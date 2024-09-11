"""Community energy workflows: admission, allocation and settlement.

Allocation is the moment shared generation becomes member energy:
each active member receives their stated basis-point share of what
the period generated, priced at the period price, and the bills are
created in the same transaction that allocates the period.  A period
whose allocated energy exceeds its generated energy is refused, and
a community whose active allocations exceed the whole is refused at
admission rather than diluted silently afterwards.
"""

from __future__ import annotations

from solarline import audit, engine, errors, permissions, store, validation


def activate_community(engine: engine.Engine, community_id: str, actor: str) -> store.Row:
    """Activate a forming community that has at least one active member."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        community = engine.store.fetch_required("energy_community", community_id)
        if community["state"] != "forming":
            raise errors.RefusalError(
                "community_not_forming", f"community {community_id} is {community['state']}"
            )
        members = engine.store.query(
            "SELECT id FROM community_member WHERE community_id = ? AND state = 'active'",
            (community_id,),
        )
        if not members:
            raise errors.RefusalError(
                "community_without_members", "an active community needs an active member"
            )
        return engine.transition("energy_community", community_id, "active", actor)


def admit_member(engine: engine.Engine, member_id: str, actor: str) -> store.Row:
    """Admit an applicant member if the allocation whole still fits.

    Active allocations plus the applicant's share may not exceed
    10,000 bp: over-subscribing the community would promise energy
    the allocation arithmetic cannot honour.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        member = engine.store.fetch_required("community_member", member_id)
        if member["state"] != "applicant":
            raise errors.RefusalError(
                "member_not_applicant", f"member {member_id} is {member['state']}"
            )
        totals = engine.store.aggregate(
            "SELECT COALESCE(SUM(allocation_bp), 0) AS allocated_bp "
            "FROM community_member WHERE community_id = ? AND state = 'active'",
            (str(member["community_id"]),),
        )
        if int(totals.get("allocated_bp") or 0) + int(member["allocation_bp"]) > validation.FULL_BP:
            raise errors.RefusalError(
                "allocation_oversubscribed",
                "active allocations would exceed the whole community",
            )
        return engine.transition("community_member", member_id, "active", actor)


def allocate_period(
    engine: engine.Engine, period_id: str, issued_on: str, due_on: str, actor: str
) -> dict[str, object]:
    """Allocate a draft period and bill every active member for their share.

    Member energy truncates toward zero per member; the unallocated
    remainder stays with the community and is reported, not spread
    over members by a rounding rule nobody stated.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    issued = validation.parse_date("issued_on", issued_on)
    due = validation.parse_date("due_on", due_on)
    if due < issued:
        raise errors.RefusalError("bill_due_before_issue", "due date precedes the issue date")
    with engine.store.transaction():
        period = engine.store.fetch_required("allocation_period", period_id)
        if period["state"] != "draft":
            raise errors.RefusalError(
                "period_not_draft", f"period {period_id} is {period['state']}"
            )
        if str(period["period_end"]) < str(period["period_start"]):
            raise errors.RefusalError("period_inverted", "period ends before it starts")
        generated = int(period["generated_wh"])
        if int(period["allocated_wh"]) > generated:
            raise errors.RefusalError(
                "allocation_exceeds_generation", "allocated energy exceeds generated energy"
            )
        members = engine.store.query(
            "SELECT id, allocation_bp FROM community_member "
            "WHERE community_id = ? AND state = 'active' ORDER BY id",
            (str(period["community_id"]),),
        )
        if not members:
            raise errors.RefusalError(
                "period_without_members", "no active member can receive energy"
            )
        price = int(period["price_cents_per_kwh"])
        bills: list[store.Row] = []
        billed_wh = 0
        for member in members:
            energy_wh = generated * int(member["allocation_bp"]) // validation.FULL_BP
            amount_cents = energy_wh * price // 1000
            billed_wh += energy_wh
            bills.append(
                engine.create(
                    "member_bill",
                    f"{period_id}-{member['id']}",
                    {
                        "member_id": str(member["id"]),
                        "period_id": period_id,
                        "energy_wh": str(energy_wh),
                        "amount_cents": validation.format_cents(amount_cents),
                        "issued_on": issued,
                        "due_on": due,
                    },
                    actor,
                )
            )
        engine.transition("allocation_period", period_id, "allocated", actor)
        return {
            "period_id": period_id,
            "bills": bills,
            "billed_wh": billed_wh,
            "unallocated_wh": generated - billed_wh,
            "billed_cents": sum(int(bill["amount_cents"]) for bill in bills),
        }


def settle_period(engine: engine.Engine, period_id: str, actor: str) -> store.Row:
    """Settle an allocated period once no member bill is still open."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        period = engine.store.fetch_required("allocation_period", period_id)
        if period["state"] != "allocated":
            raise errors.RefusalError(
                "period_not_allocated", f"period {period_id} is {period['state']}"
            )
        open_bills = engine.store.query(
            "SELECT id FROM member_bill WHERE period_id = ? AND state IN ('issued', 'overdue')",
            (period_id,),
        )
        if open_bills:
            raise errors.RefusalError(
                "period_open_bills", f"{len(open_bills)} member bill(s) are still open"
            )
        return engine.transition("allocation_period", period_id, "settled", actor)


def pay_member_bill(engine: engine.Engine, bill_id: str, paid_on: str, actor: str) -> store.Row:
    """Record payment of an issued or overdue member bill on a stated day."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    day = validation.parse_date("paid_on", paid_on)
    with engine.store.transaction():
        bill = engine.store.fetch_required("member_bill", bill_id)
        if bill["state"] not in ("issued", "overdue"):
            raise errors.RefusalError("bill_not_open", f"bill {bill_id} is {bill['state']}")
        if day < str(bill["issued_on"]):
            raise errors.RefusalError("paid_before_issue", "payment day precedes the issue day")
        engine.update("member_bill", bill_id, {"paid_on": day}, actor)
        return engine.transition("member_bill", bill_id, "paid", actor)
