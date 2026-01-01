"""Protection book: lightning currency, earthing, surge, arc flash."""

from __future__ import annotations

from solarline import store, validation
from solarline.reports_common import Book


def protection_book(store: store.Store, as_of: str) -> Book:
    """Inspection overdue, earthing verdicts and device currency."""
    lightning = store.query(
        "SELECT id, site_id, protection_class, inspection_due_on "
        "FROM lightning_protection WHERE state IN ('installed', 'inspected') "
        "AND inspection_due_on < ? ORDER BY inspection_due_on",
        (validation.parse_date("as_of", as_of),),
    )
    earthing = store.aggregate(
        "SELECT COUNT(*) AS verified, "
        "SUM(CASE WHEN verdict = 'pass' THEN 1 ELSE 0 END) AS passed, "
        "COALESCE(MAX(resistance_milliohm), 0) AS highest_milliohm "
        "FROM earthing_test WHERE state = 'verified'"
    )
    surge = store.query(
        """
        SELECT device_type, COUNT(*) AS devices,
               SUM(CASE WHEN state = 'degraded' THEN 1 ELSE 0 END) AS degraded
        FROM surge_device WHERE state IN ('installed', 'degraded')
        GROUP BY device_type ORDER BY device_type
        """
    )
    arc = store.aggregate(
        "SELECT COUNT(*) AS issued, "
        "COALESCE(MAX(incident_energy_cal_x100), 0) AS highest_cal_x100 "
        "FROM arc_flash_study WHERE state = 'issued'"
    )
    verified = validation.int_or_zero(earthing, "verified")
    passed = validation.int_or_zero(earthing, "passed")
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "lightning_inspection_overdue": lightning,
        "earthing_verified": verified,
        "earthing_pass_bp": validation.ratio_bp("passed", passed, "verified", verified),
        "highest_earth_resistance_milliohm": validation.int_or_zero(earthing, "highest_milliohm"),
        "surge_by_type": surge,
        "arc_flash_issued": validation.int_or_zero(arc, "issued"),
        "highest_incident_energy_cal_x100": validation.int_or_zero(arc, "highest_cal_x100"),
    }
