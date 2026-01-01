"""Community books: membership, allocation cover and bill ageing."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def community_book(store: store.Store, as_of: str) -> Book:
    """Communities with active members, shares and allocation cover."""
    communities = store.query(
        """
        SELECT c.id, c.name, c.region, c.state, c.capacity_w,
               COUNT(m.id) AS active_members,
               COALESCE(SUM(m.shares), 0) AS shares,
               COALESCE(SUM(m.allocation_bp), 0) AS allocated_bp
        FROM energy_community c
        LEFT JOIN community_member m
          ON m.community_id = c.id AND m.state = 'active'
        GROUP BY c.id ORDER BY c.name
        """
    )
    for row in communities:
        row["unallocated_bp"] = 10_000 - int(row["allocated_bp"])
    totals = store.aggregate(
        "SELECT COUNT(*) AS communities, "
        "SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS active, "
        "COALESCE(SUM(capacity_w), 0) AS capacity_w FROM energy_community"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "communities": communities,
        "community_count": validation.int_or_zero(totals, "communities"),
        "active_communities": validation.int_or_zero(totals, "active"),
        "capacity_w": validation.int_or_zero(totals, "capacity_w"),
    }


def allocation_book(store: store.Store, as_of: str) -> Book:
    """Allocation periods with generated, allocated and billed energy."""
    periods = store.query(
        """
        SELECT p.id, p.community_id, p.state, p.period_start, p.period_end,
               p.generated_wh, p.allocated_wh,
               COUNT(b.id) AS bills,
               COALESCE(SUM(b.energy_wh), 0) AS billed_wh,
               COALESCE(SUM(b.amount_cents), 0) AS billed_cents
        FROM allocation_period p
        LEFT JOIN member_bill b ON b.period_id = p.id
        GROUP BY p.id ORDER BY p.period_start
        """
    )
    for row in periods:
        over = int(row["allocated_wh"]) > int(row["generated_wh"])
        row["over_allocated"] = over
        row["allocation_rate_bp"] = (
            None
            if over
            else validation.ratio_bp(
                "allocated_wh", int(row["allocated_wh"]), "generated_wh", int(row["generated_wh"])
            )
        )
    open_totals = store.aggregate(
        "SELECT COUNT(*) AS open_bills, COALESCE(SUM(amount_cents), 0) AS open_cents "
        "FROM member_bill WHERE state IN ('issued', 'overdue')"
    )
    overdue = store.query(
        "SELECT id, member_id, amount_cents, due_on FROM member_bill "
        "WHERE state IN ('issued', 'overdue') AND due_on < ? ORDER BY due_on",
        (validation.parse_date("as_of", as_of),),
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "periods": periods,
        "open_bills": validation.int_or_zero(open_totals, "open_bills"),
        "open_cents": validation.int_or_zero(open_totals, "open_cents"),
        "overdue_bills": overdue,
    }
