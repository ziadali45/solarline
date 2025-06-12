"""Tariff books: live plans, modelled savings and commitment outcomes."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def tariff_book(store: store.Store, as_of: str) -> Book:
    """Active plans with their priced windows and expiry exposure."""
    day = validation.parse_date("as_of", as_of)
    plans = store.query(
        """
        SELECT p.id, p.customer_id, p.supplier_name, p.plan_code,
               p.standing_charge_cents_per_day, p.export_price_cents_per_kwh,
               p.valid_until,
               COUNT(t.id) AS active_periods,
               MIN(t.import_price_cents_per_kwh) AS cheapest_cents_per_kwh,
               MAX(t.import_price_cents_per_kwh) AS dearest_cents_per_kwh
        FROM tariff_plan p
        LEFT JOIN tariff_period t ON t.plan_id = p.id AND t.state = 'active'
        WHERE p.state = 'active'
        GROUP BY p.id ORDER BY p.valid_until
        """
    )
    expiring = [row for row in plans if str(row["valid_until"]) < day]
    return {"as_of": day, "active_plans": plans, "expired_but_active": expiring}


def optimisation_book(store: store.Store, as_of: str) -> Book:
    """Modelled savings by strategy from issued and accepted runs."""
    day = validation.parse_date("as_of", as_of)
    by_strategy = store.query(
        """
        SELECT strategy, COUNT(*) AS runs,
               COALESCE(SUM(baseline_cost_cents), 0) AS baseline_cents,
               COALESCE(SUM(optimised_cost_cents), 0) AS optimised_cents,
               COALESCE(SUM(shifted_wh), 0) AS shifted_wh
        FROM optimisation_run
        WHERE state IN ('issued', 'accepted') AND period_end <= ?
        GROUP BY strategy ORDER BY strategy
        """,
        (day,),
    )
    for row in by_strategy:
        row["modelled_saving_cents"] = int(row["baseline_cents"]) - int(row["optimised_cents"])
        row["saving_rate_bp"] = validation.ratio_bp(
            "modelled_saving_cents",
            max(int(row["modelled_saving_cents"]), 0),
            "baseline_cents",
            int(row["baseline_cents"]),
        )
    totals = store.aggregate(
        "SELECT COALESCE(SUM(baseline_cost_cents - optimised_cost_cents), 0) "
        "AS saving_cents, COALESCE(SUM(shifted_wh), 0) AS shifted_wh "
        "FROM optimisation_run "
        "WHERE state IN ('issued', 'accepted') AND period_end <= ?",
        (day,),
    )
    return {
        "as_of": day,
        "by_strategy": by_strategy,
        "modelled_saving_cents": validation.int_or_zero(totals, "saving_cents"),
        "shifted_wh": validation.int_or_zero(totals, "shifted_wh"),
    }


def commitment_book(store: store.Store, as_of: str) -> Book:
    """Savings commitments: promised against measured, hit rate."""
    day = validation.parse_date("as_of", as_of)
    commitments = store.query(
        """
        SELECT id, customer_id, state, committed_saving_cents,
               measured_saving_cents, confidence_bp, committed_on, measured_on
        FROM savings_commitment
        WHERE committed_on <= ?
        ORDER BY committed_on, id
        """,
        (day,),
    )
    judged = store.aggregate(
        "SELECT SUM(CASE WHEN state = 'met' THEN 1 ELSE 0 END) AS met, "
        "SUM(CASE WHEN state IN ('met', 'missed') THEN 1 ELSE 0 END) AS judged, "
        "COALESCE(SUM(committed_saving_cents), 0) AS committed_cents, "
        "COALESCE(SUM(measured_saving_cents), 0) AS measured_cents "
        "FROM savings_commitment WHERE committed_on <= ?",
        (day,),
    )
    met = validation.int_or_zero(judged, "met")
    judged_count = validation.int_or_zero(judged, "judged")
    return {
        "as_of": day,
        "commitments": commitments,
        "committed_cents": validation.int_or_zero(judged, "committed_cents"),
        "measured_cents": validation.int_or_zero(judged, "measured_cents"),
        "hit_rate_bp": validation.ratio_bp("met", met, "judged", judged_count),
    }
