"""Asset registry books: components, transfers, retirements, values."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def component_book(store: store.Store, as_of: str) -> Book:
    """Components by kind and state, end-of-life exposure by date.

    A component is past expected life when installed_on plus its
    stated life falls before the as-of date; the count is computed
    in SQL with date arithmetic, never per-row in Python.
    """
    day = validation.parse_date("as_of", as_of)
    by_kind = store.query(
        """
        SELECT kind, state, COUNT(*) AS components,
               COALESCE(SUM(replacement_cost_cents), 0) AS replacement_cents
        FROM asset_component
        GROUP BY kind, state ORDER BY kind, state
        """
    )
    past_life = store.query(
        "SELECT id, asset_id, kind, installed_on, expected_life_days, "
        "replacement_cost_cents FROM asset_component "
        "WHERE state IN ('in_service', 'degraded') "
        "AND date(installed_on, '+' || expected_life_days || ' days') < ? "
        "ORDER BY installed_on",
        (day,),
    )
    totals = store.aggregate(
        "SELECT SUM(CASE WHEN state IN ('degraded', 'failed') THEN 1 ELSE 0 END) "
        "AS unhealthy, "
        "SUM(CASE WHEN state IN ('in_service', 'degraded', 'failed') THEN 1 ELSE 0 END) "
        "AS live FROM asset_component"
    )
    unhealthy = validation.int_or_zero(totals, "unhealthy")
    live = validation.int_or_zero(totals, "live")
    return {
        "as_of": day,
        "by_kind": by_kind,
        "past_expected_life": past_life,
        "past_life_replacement_cents": sum(int(row["replacement_cost_cents"]) for row in past_life),
        "unhealthy_rate_bp": validation.ratio_bp("unhealthy", unhealthy, "live", live),
    }


def transfer_book(store: store.Store, as_of: str) -> Book:
    """Transfers by reason and state, transport spend, stuck in transit."""
    day = validation.parse_date("as_of", as_of)
    by_reason = store.query(
        """
        SELECT reason, state, COUNT(*) AS transfers,
               COALESCE(SUM(transport_cost_cents), 0) AS transport_cents
        FROM asset_transfer
        GROUP BY reason, state ORDER BY reason, state
        """
    )
    stuck = store.query(
        "SELECT id, asset_id, from_site_id, to_site_id, moved_on "
        "FROM asset_transfer WHERE state = 'in_transit' AND moved_on < ? "
        "ORDER BY moved_on",
        (day,),
    )
    for row in stuck:
        row["days_in_transit"] = (
            validation.stored_date(day) - validation.stored_date(str(row["moved_on"]))
        ).days
    return {"as_of": day, "by_reason": by_reason, "stuck_in_transit": stuck}


def retirement_book(store: store.Store, as_of: str) -> Book:
    """Retirements by method with net residual after disposal cost."""
    day = validation.parse_date("as_of", as_of)
    by_method = store.query(
        """
        SELECT method, state, COUNT(*) AS retirements,
               COALESCE(SUM(residual_value_cents), 0) AS residual_total_cents,
               COALESCE(SUM(disposal_cost_cents), 0) AS disposal_total_cents
        FROM asset_retirement
        WHERE retired_on <= ?
        GROUP BY method, state ORDER BY method, state
        """,
        (day,),
    )
    for row in by_method:
        row["net_cents"] = int(row["residual_total_cents"]) - int(row["disposal_total_cents"])
    pending = store.query(
        "SELECT id, asset_id, method, retired_on FROM asset_retirement "
        "WHERE state IN ('proposed', 'approved') ORDER BY retired_on"
    )
    return {"as_of": day, "by_method": by_method, "pending": pending}


def valuation_book(store: store.Store, as_of: str) -> Book:
    """Issued valuations: book against market, impairment exposure."""
    day = validation.parse_date("as_of", as_of)
    issued = store.query(
        """
        SELECT asset_id, valued_on, book_value_cents, market_value_cents, basis
        FROM asset_valuation
        WHERE state = 'issued' AND valued_on <= ?
        ORDER BY asset_id
        """,
        (day,),
    )
    for row in issued:
        row["variance_cents"] = int(row["market_value_cents"]) - int(row["book_value_cents"])
    totals = store.aggregate(
        "SELECT COALESCE(SUM(book_value_cents), 0) AS book_cents, "
        "COALESCE(SUM(market_value_cents), 0) AS market_cents "
        "FROM asset_valuation WHERE state = 'issued' AND valued_on <= ?",
        (day,),
    )
    book_cents = validation.int_or_zero(totals, "book_cents")
    market_cents = validation.int_or_zero(totals, "market_cents")
    impaired = [row for row in issued if int(row["variance_cents"]) < 0]
    return {
        "as_of": day,
        "issued": issued,
        "book_value_cents": book_cents,
        "market_value_cents": market_cents,
        "variance_cents": market_cents - book_cents,
        "impaired_assets": impaired,
    }
