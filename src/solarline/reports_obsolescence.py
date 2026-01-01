"""Obsolescence book: notices, cover shortfall and buy spend."""

from __future__ import annotations

from solarline import services_obsolescence, store, validation
from solarline.reports_common import Book


def obsolescence_book(store: store.Store, as_of: str) -> Book:
    """Open notices, forecast shortfalls and committed buy spend."""
    notices = store.query(
        """
        SELECT severity, COUNT(*) AS notices,
               SUM(CASE WHEN state != 'actioned' THEN 1 ELSE 0 END) AS open_notices
        FROM obsolescence_notice GROUP BY severity ORDER BY severity
        """
    )
    urgent = store.query(
        "SELECT id, part_ref, manufacturer, last_order_on, severity "
        "FROM obsolescence_notice WHERE state != 'actioned' "
        "AND last_order_on <= ? ORDER BY last_order_on",
        (validation.parse_date("as_of", as_of),),
    )
    forecasts = store.query("SELECT * FROM spare_forecast WHERE state = 'issued' ORDER BY part_ref")
    shortfalls = [
        {
            "id": row["id"],
            "part_ref": row["part_ref"],
            "expected_demand": services_obsolescence.expected_demand(
                int(row["installed_base"]),
                int(row["annual_failure_bp"]),
                int(row["horizon_years"]),
            ),
            "stock_on_hand": int(row["stock_on_hand"]),
            "shortfall": services_obsolescence.shortfall(row),
        }
        for row in forecasts
    ]
    buys = store.aggregate(
        "SELECT COUNT(*) AS buys, "
        "COALESCE(SUM(quantity * unit_cost_cents), 0) AS committed_cents, "
        "COALESCE(SUM(CASE WHEN state = 'received' "
        "THEN quantity * unit_cost_cents ELSE 0 END), 0) AS received_cents "
        "FROM last_time_buy WHERE state IN ('approved', 'ordered', 'received')"
    )
    supersessions = store.aggregate(
        "SELECT COUNT(*) AS records, "
        "SUM(CASE WHEN state = 'effective' THEN 1 ELSE 0 END) AS effective "
        "FROM supersession"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "notices_by_severity": notices,
        "notices_past_last_order": urgent,
        "forecast_shortfalls": shortfalls,
        "total_shortfall": sum(item["shortfall"] for item in shortfalls),
        "buys_committed_cents": validation.int_or_zero(buys, "committed_cents"),
        "buys_received_cents": validation.int_or_zero(buys, "received_cents"),
        "supersessions_effective": validation.int_or_zero(supersessions, "effective"),
    }
