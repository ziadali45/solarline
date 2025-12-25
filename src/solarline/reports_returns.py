"""Returns logistics books: shipments in flight and claim decisions."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def rma_logistics_book(store: store.Store, as_of: str) -> Book:
    """Shipments by direction and state, freight spent, overdue in transit."""
    by_lane = store.query(
        """
        SELECT direction, state, COUNT(*) AS shipments,
               COALESCE(SUM(freight_cents), 0) AS freight_cents,
               COALESCE(SUM(units), 0) AS units
        FROM rma_shipment
        GROUP BY direction, state ORDER BY direction, state
        """
    )
    overdue = store.query(
        "SELECT id, rma_id, carrier, tracking_reference, expected_on "
        "FROM rma_shipment WHERE state = 'in_transit' AND expected_on < ? "
        "ORDER BY expected_on",
        (validation.parse_date("as_of", as_of),),
    )
    delivered = store.aggregate(
        "SELECT SUM(CASE WHEN state = 'delivered' THEN 1 ELSE 0 END) AS done, "
        "SUM(CASE WHEN state IN ('delivered', 'lost', 'returned') THEN 1 ELSE 0 END) "
        "AS finished FROM rma_shipment"
    )
    done = validation.int_or_zero(delivered, "done")
    finished = validation.int_or_zero(delivered, "finished")
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "by_lane": by_lane,
        "overdue_in_transit": overdue,
        "delivery_rate_bp": validation.ratio_bp("delivered", done, "finished", finished),
    }


def claim_decision_book(store: store.Store, as_of: str) -> Book:
    """Assessment decisions: cover rate, assessed value and deductibles."""
    by_decision = store.query(
        """
        SELECT decision, COUNT(*) AS assessments,
               COALESCE(SUM(assessed_value_cents), 0) AS assessed_cents,
               COALESCE(SUM(deductible_cents), 0) AS deductible_cents
        FROM claim_assessment
        WHERE state IN ('issued', 'disputed', 'settled') AND assessed_on <= ?
        GROUP BY decision ORDER BY decision
        """,
        (validation.parse_date("as_of", as_of),),
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS decided, "
        "SUM(CASE WHEN decision IN ('covered', 'part_covered') THEN 1 ELSE 0 END) "
        "AS covered FROM claim_assessment "
        "WHERE state IN ('issued', 'disputed', 'settled') AND assessed_on <= ?",
        (validation.parse_date("as_of", as_of),),
    )
    decided = validation.int_or_zero(totals, "decided")
    covered = validation.int_or_zero(totals, "covered")
    open_disputes = store.query(
        "SELECT id, warranty_id, assessed_value_cents, assessed_on "
        "FROM claim_assessment WHERE state = 'disputed' ORDER BY assessed_on"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "by_decision": by_decision,
        "cover_rate_bp": validation.ratio_bp("covered", covered, "decided", decided),
        "open_disputes": open_disputes,
    }
