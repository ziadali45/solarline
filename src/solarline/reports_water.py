"""Water book: flood verdicts, attenuation cover, consents, silt."""

from __future__ import annotations

from solarline import drainage_math, services_water, store, validation
from solarline.reports_common import Book


def water_book(store: store.Store, as_of: str) -> Book:
    """Drainage cover per plan, consent currency and silt due."""
    plans = store.query(
        "SELECT * FROM drainage_plan WHERE state IN ('approved', 'built') ORDER BY id"
    )
    cover = []
    for plan in plans:
        required = drainage_math.required_attenuation_m3(
            int(plan["impermeable_area_m2"]),
            int(plan["design_rainfall_mm"]),
            int(plan["discharge_limit_lps"]),
            services_water.DESIGN_STORM_MINUTES,
        )
        cover.append(
            {
                "id": plan["id"],
                "site_id": plan["site_id"],
                "attenuation_m3": int(plan["attenuation_m3"]),
                "required_m3": required,
                "shortfall_m3": drainage_math.attenuation_shortfall_m3(
                    int(plan["attenuation_m3"]), required
                ),
            }
        )
    consents = store.query(
        "SELECT id, site_id, watercourse, consent_ref, expires_on "
        "FROM watercourse_consent WHERE state = 'granted' AND expires_on <= ? "
        "ORDER BY expires_on",
        (validation.parse_date("as_of", as_of),),
    )
    silt_due = store.query(
        "SELECT id, site_id, kind, location_ref, inspection_due_on "
        "FROM silt_control WHERE state IN ('installed', 'inspected') "
        "AND inspection_due_on < ? ORDER BY inspection_due_on",
        (validation.parse_date("as_of", as_of),),
    )
    flood = store.aggregate(
        "SELECT COUNT(*) AS issued, "
        "SUM(CASE WHEN verdict = 'fail' THEN 1 ELSE 0 END) AS failed, "
        "COALESCE(MAX(peak_depth_mm), 0) AS deepest_mm "
        "FROM flood_risk_assessment WHERE state = 'issued'"
    )
    samples = store.aggregate(
        "SELECT COUNT(*) AS reported, "
        "SUM(CASE WHEN verdict = 'pass' THEN 1 ELSE 0 END) AS passed "
        "FROM water_quality_sample WHERE state = 'reported'"
    )
    reported = validation.int_or_zero(samples, "reported")
    passed = validation.int_or_zero(samples, "passed")
    return {
        "as_of": validation.parse_date("as_of", as_of),
        "drainage_cover": cover,
        "consents_expiring": consents,
        "silt_inspection_overdue": silt_due,
        "flood_assessments_issued": validation.int_or_zero(flood, "issued"),
        "flood_assessments_failed": validation.int_or_zero(flood, "failed"),
        "deepest_peak_depth_mm": validation.int_or_zero(flood, "deepest_mm"),
        "water_quality_pass_bp": validation.ratio_bp("passed", passed, "reported", reported),
    }
