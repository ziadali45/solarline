"""Drone book: flights, survey coverage and open defects."""

from __future__ import annotations

from typing import Any

from solarline import services_drone, store, validation

Book = dict[str, Any]


def drone_book(store: store.Store, as_of: str) -> Book:
    """Flight hours, delivered coverage and defects by severity."""
    day = validation.parse_date("as_of", as_of)
    flights = store.aggregate(
        "SELECT COUNT(*) AS flights, "
        "SUM(CASE WHEN state = 'flown' THEN 1 ELSE 0 END) AS flown, "
        "SUM(CASE WHEN state = 'aborted' THEN 1 ELSE 0 END) AS aborted, "
        "COALESCE(SUM(CASE WHEN state = 'flown' "
        "THEN duration_minutes ELSE 0 END), 0) AS flown_minutes "
        "FROM drone_flight"
    )
    surveys = store.aggregate(
        "SELECT COUNT(*) AS surveys, "
        "SUM(CASE WHEN state = 'delivered' THEN 1 ELSE 0 END) AS delivered, "
        "COALESCE(SUM(modules_scanned), 0) AS modules_scanned, "
        "COALESCE(SUM(hot_spots), 0) AS hot_spots, "
        "MIN(coverage_bp) AS thinnest_coverage_bp "
        "FROM thermography_survey WHERE state IN ('analysed', 'delivered')"
    )
    defects = store.query(
        """
        SELECT severity, COUNT(*) AS defects,
               SUM(CASE WHEN state != 'resolved' THEN 1 ELSE 0 END) AS open_defects,
               COALESCE(SUM(module_count), 0) AS modules
        FROM defect_finding GROUP BY severity ORDER BY severity
        """
    )
    open_critical = store.query(
        "SELECT id, survey_id, defect_kind, location_ref FROM defect_finding "
        "WHERE severity = 'critical' AND state = 'open' ORDER BY id"
    )
    modules = int(surveys.get("modules_scanned") or 0)
    hot_spots = int(surveys.get("hot_spots") or 0)
    return {
        "as_of": day,
        "flights": int(flights.get("flights") or 0),
        "flights_flown": int(flights.get("flown") or 0),
        "flights_aborted": int(flights.get("aborted") or 0),
        "flown_minutes": int(flights.get("flown_minutes") or 0),
        "surveys_delivered": int(surveys.get("delivered") or 0),
        "modules_scanned": modules,
        "hot_spots": hot_spots,
        "hot_spot_rate_bp": services_drone.hot_spot_rate_bp(hot_spots, modules)
        if hot_spots <= modules
        else None,
        "thinnest_coverage_bp": surveys.get("thinnest_coverage_bp"),
        "defects_by_severity": defects,
        "open_critical_defects": open_critical,
    }
