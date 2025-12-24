"""End-of-life book: decommissioning, mass balance and proceeds."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def eol_book(store: store.Store, as_of: str) -> Book:
    """Plans by state, recycling mass balance and scrap proceeds."""
    plans = store.query(
        """
        SELECT state, COUNT(*) AS plans,
               COALESCE(SUM(panel_count), 0) AS panels,
               COALESCE(SUM(estimated_cost_cents), 0) AS estimated_cost_cents
        FROM decommissioning_plan GROUP BY state ORDER BY state
        """
    )
    recycling = store.query(
        """
        SELECT material, COUNT(*) AS batches,
               COALESCE(SUM(mass_in_kg), 0) AS mass_in_kg,
               COALESCE(SUM(mass_recovered_kg), 0) AS mass_recovered_kg
        FROM recycling_batch WHERE state = 'processed'
        GROUP BY material ORDER BY material
        """
    )
    overdue_restoration = store.query(
        "SELECT id, site_id, restoration_due_on FROM decommissioning_plan "
        "WHERE state IN ('approved', 'in_progress') "
        "AND restoration_due_on < ? ORDER BY restoration_due_on",
        (validation.parse_date("as_of", as_of),),
    )
    totals = store.aggregate(
        "SELECT COALESCE(SUM(mass_in_kg), 0) AS mass_in, "
        "COALESCE(SUM(mass_recovered_kg), 0) AS recovered "
        "FROM recycling_batch WHERE state = 'processed'"
    )
    mass_in = validation.int_or_zero(totals, "mass_in")
    recovered = validation.int_or_zero(totals, "recovered")
    proceeds = store.aggregate(
        "SELECT COALESCE(SUM(proceeds_cents), 0) AS settled, "
        "COALESCE(SUM(CASE WHEN state != 'settled' "
        "THEN proceeds_cents ELSE 0 END), 0) AS outstanding "
        "FROM material_recovery_record"
    )
    waste = store.aggregate(
        "SELECT COUNT(*) AS notes, "
        "COALESCE(SUM(mass_kg), 0) AS mass_kg, "
        "SUM(CASE WHEN state != 'received' THEN 1 ELSE 0 END) AS open_notes "
        "FROM waste_transfer_note"
    )
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "plans": plans,
        "recycling": recycling,
        "overdue_restoration": overdue_restoration,
        "recovery_bp": validation.ratio_bp("recovered", recovered, "sent", mass_in),
        "proceeds_settled_cents": validation.int_or_zero(proceeds, "settled"),
        "proceeds_outstanding_cents": validation.int_or_zero(proceeds, "outstanding"),
        "waste_notes": validation.int_or_zero(waste, "notes"),
        "waste_mass_kg": validation.int_or_zero(waste, "mass_kg"),
        "waste_open_notes": validation.int_or_zero(waste, "open_notes"),
    }
