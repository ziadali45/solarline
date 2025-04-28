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
    baseline = int(uplift.get("baseline") or 0)
    actual = int(uplift.get("actual") or 0)
    upgrades = store.aggregate(
        "SELECT COUNT(*) AS commissioned, "
        "COALESCE(SUM(new_capacity_w - old_capacity_w), 0) AS capacity_gain_w "
        "FROM inverter_upgrade WHERE state = 'commissioned'"
    )
    return {
        "as_of": day,
        "assessments_issued": int(assessments.get("issued") or 0),
        "capacity_gain_w": int(assessments.get("capacity_gain_w") or 0),
        "projected_gain_kwh": int(assessments.get("projected_gain_kwh") or 0),
        "programmes_in_progress": progress,
        "verified_uplift_bp": services_repowering.uplift_bp(baseline, actual),
        "uplift_records_verified": int(uplift.get("records") or 0),
        "inverter_upgrades_commissioned": int(upgrades.get("commissioned") or 0),
        "inverter_capacity_gain_w": int(upgrades.get("capacity_gain_w") or 0),
    }
