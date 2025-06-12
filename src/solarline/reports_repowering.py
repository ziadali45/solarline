"""Repowering book: capacity gain, programme progress, uplift."""

from __future__ import annotations

from typing import Any

from solarline import services_repowering, store, validation

Book = dict[str, Any]


def repowering_book(store: store.Store, as_of: str) -> Book:
    """Issued assessments, replacement progress and verified uplift."""
    day = validation.parse_date("as_of", as_of)
    assessments = store.aggregate(
        "SELECT COUNT(*) AS issued, "
        "COALESCE(SUM(proposed_capacity_w - current_capacity_w), 0) AS capacity_gain_w, "
        "COALESCE(SUM(projected_yield_kwh - current_yield_kwh), 0) AS projected_gain_kwh "
        "FROM repowering_assessment WHERE state = 'issued'"
    )
    programmes = store.query(
        "SELECT id, site_id, modules_planned, modules_replaced, finishes_on "
        "FROM module_replacement_programme WHERE state = 'in_progress' "
        "ORDER BY finishes_on"
    )
    progress = [
        {
            **row,
            "progress_bp": validation.ratio_bp(
                "replaced",
                int(row["modules_replaced"]),
                "planned",
                int(row["modules_planned"]),
            ),
        }
        for row in programmes
    ]
    uplift = store.aggregate(
        "SELECT COALESCE(SUM(baseline_kwh), 0) AS baseline, "
        "COALESCE(SUM(actual_kwh), 0) AS actual, COUNT(*) AS records "
        "FROM yield_uplift_record WHERE state = 'verified'"
    )
    baseline = validation.int_or_zero(uplift, "baseline")
    actual = validation.int_or_zero(uplift, "actual")
    upgrades = store.aggregate(
        "SELECT COUNT(*) AS commissioned, "
        "COALESCE(SUM(new_capacity_w - old_capacity_w), 0) AS capacity_gain_w "
        "FROM inverter_upgrade WHERE state = 'commissioned'"
    )
    return {
        "as_of": day,
        "assessments_issued": validation.int_or_zero(assessments, "issued"),
        "capacity_gain_w": validation.int_or_zero(assessments, "capacity_gain_w"),
        "projected_gain_kwh": validation.int_or_zero(assessments, "projected_gain_kwh"),
        "programmes_in_progress": progress,
        "verified_uplift_bp": services_repowering.uplift_bp(baseline, actual),
        "uplift_records_verified": validation.int_or_zero(uplift, "records"),
        "inverter_upgrades_commissioned": validation.int_or_zero(upgrades, "commissioned"),
        "inverter_capacity_gain_w": validation.int_or_zero(upgrades, "capacity_gain_w"),
    }
