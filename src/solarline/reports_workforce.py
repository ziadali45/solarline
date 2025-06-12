"""Workforce books: approved trades, hours, expenses and fleet."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def workforce_book(store: store.Store, as_of: str) -> Book:
    """Subcontractors by trade with lapsed insurance, plus hours."""
    day = validation.parse_date("as_of", as_of)
    trades = store.query(
        """
        SELECT trade, COUNT(*) AS subcontractors,
               SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END) AS approved,
               COALESCE(SUM(CASE WHEN state = 'approved'
                   THEN day_rate_cents ELSE 0 END), 0) AS approved_day_rate_cents
        FROM subcontractor WHERE state != 'offboarded'
        GROUP BY trade ORDER BY trade
        """
    )
    lapsed = store.query(
        "SELECT id, name, trade, insurance_expires_on FROM subcontractor "
        "WHERE state = 'approved' AND insurance_expires_on < ? "
        "ORDER BY insurance_expires_on",
        (day,),
    )
    hours = store.aggregate(
        "SELECT COALESCE(SUM(minutes_worked), 0) AS minutes, "
        "COALESCE(SUM(overtime_minutes), 0) AS overtime, "
        "SUM(CASE WHEN state = 'submitted' THEN 1 ELSE 0 END) AS awaiting_approval "
        "FROM timesheet WHERE state IN ('submitted', 'approved', 'paid')"
    )
    minutes = validation.int_or_zero(hours, "minutes")
    overtime = validation.int_or_zero(hours, "overtime")
    expenses = store.aggregate(
        "SELECT COALESCE(SUM(CASE WHEN state IN ('submitted', 'approved') "
        "THEN amount_cents ELSE 0 END), 0) AS outstanding_cents, "
        "COALESCE(SUM(CASE WHEN state = 'reimbursed' THEN amount_cents ELSE 0 END), 0) "
        "AS reimbursed_cents FROM expense_claim"
    )
    return {
        "as_of": day,
        "by_trade": trades,
        "insurance_lapsed": lapsed,
        "minutes_worked": minutes,
        "overtime_minutes": overtime,
        "overtime_bp": validation.ratio_bp("overtime", overtime, "minutes", minutes),
        "timesheets_awaiting_approval": validation.int_or_zero(hours, "awaiting_approval"),
        "expenses_outstanding_cents": validation.int_or_zero(expenses, "outstanding_cents"),
        "expenses_reimbursed_cents": validation.int_or_zero(expenses, "reimbursed_cents"),
    }


def fleet_book(store: store.Store, as_of: str) -> Book:
    """Vehicles by kind with MOT and insurance deadlines passed."""
    day = validation.parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT kind, COUNT(*) AS vehicles,
               SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS active,
               COALESCE(SUM(odometer_km), 0) AS total_odometer_km
        FROM vehicle WHERE state != 'retired'
        GROUP BY kind ORDER BY kind
        """
    )
    attention = store.query(
        "SELECT id, registration, kind, state, mot_due_on, insured_until "
        "FROM vehicle WHERE state = 'active' "
        "AND (mot_due_on < ? OR insured_until < ?) ORDER BY registration",
        (day, day),
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS vehicles, "
        "SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS active "
        "FROM vehicle WHERE state != 'retired'"
    )
    vehicles = validation.int_or_zero(totals, "vehicles")
    active = validation.int_or_zero(totals, "active")
    return {
        "as_of": day,
        "by_kind": rows,
        "vehicle_count": vehicles,
        "active_vehicles": active,
        "active_bp": validation.ratio_bp("active", active, "vehicles", vehicles),
        "needs_attention": attention,
    }
