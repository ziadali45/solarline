"""Charging books: point availability, session energy and roaming."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def charging_book(store: store.Store, as_of: str) -> Book:
    """Charge points by state with session energy and billed revenue."""
    points = store.query(
        """
        SELECT cp.id, cp.site_id, cp.code, cp.state, cp.rated_w, cp.connector,
               COUNT(s.id) AS sessions,
               COALESCE(SUM(s.energy_wh), 0) AS energy_wh,
               COALESCE(SUM(s.idle_minutes), 0) AS idle_minutes,
               COALESCE(SUM(s.amount_cents), 0) AS amount_cents
        FROM charge_point cp
        LEFT JOIN charging_session s ON s.charge_point_id = cp.id
          AND s.state IN ('completed', 'billed')
        GROUP BY cp.id ORDER BY cp.code
        """
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS points, "
        "SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS active, "
        "SUM(CASE WHEN state = 'faulted' THEN 1 ELSE 0 END) AS faulted, "
        "COALESCE(SUM(rated_w), 0) AS rated_w FROM charge_point"
    )
    point_count = validation.int_or_zero(totals, "points")
    active = validation.int_or_zero(totals, "active")
    open_sessions = store.query(
        "SELECT id, charge_point_id, customer_id, started_on FROM charging_session "
        "WHERE state = 'open' ORDER BY started_on"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "charge_points": points,
        "point_count": point_count,
        "active_points": active,
        "faulted_points": validation.int_or_zero(totals, "faulted"),
        "rated_w": validation.int_or_zero(totals, "rated_w"),
        "availability_bp": validation.ratio_bp("active_points", active, "point_count", point_count),
        "open_sessions": open_sessions,
    }


def roaming_book(store: store.Store, as_of: str) -> Book:
    """Roaming partners with live tariffs and fee exposure."""
    partners = store.query(
        """
        SELECT p.id, p.name, p.country_code, p.state, p.fee_bp,
               COUNT(t.id) AS active_tariffs,
               MIN(t.price_cents_per_kwh) AS cheapest_cents_per_kwh,
               MAX(t.valid_until) AS latest_valid_until
        FROM roaming_partner p
        LEFT JOIN charging_tariff t ON t.partner_id = p.id AND t.state = 'active'
        GROUP BY p.id ORDER BY p.name
        """
    )
    expired = store.query(
        "SELECT id, name, valid_until FROM charging_tariff "
        "WHERE state = 'active' AND valid_until < ? ORDER BY valid_until",
        (validation.parse_date("as_of", as_of),),
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS partners, "
        "SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS active "
        "FROM roaming_partner"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "partners": partners,
        "partner_count": validation.int_or_zero(totals, "partners"),
        "active_partners": validation.int_or_zero(totals, "active"),
        "expired_but_active_tariffs": expired,
    }
