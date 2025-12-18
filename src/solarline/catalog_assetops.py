"""
Asset operations: Insurance valuations, spares audits, tool calibrations and vehicle
replacements keep the asset base proven.
"""

from __future__ import annotations

from solarline import declarations

INSURANCE_VALUATION = declarations.chain(
    "finance",
    name="insurance_valuation",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "cents:value_cents",
        "cents:insured_cents",
        "day:valued_on",
        "text:valuer",
    ),
    states=("draft", "agreed", "filed"),
    readonly_fields=("site_id", "value_cents"),
    summary_fields=("site_id", "value_cents", "insured_cents", "valued_on"),
    unique_fields=("site_id", "valued_on"),
)

SPARES_AUDIT = declarations.chain(
    "ops",
    name="spares_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:audited_on",
        "int:lines_counted",
        "int:lines_expected",
        "int:variances",
    ),
    states=("scheduled", "counted", "closed"),
    readonly_fields=("site_id", "audited_on"),
    summary_fields=("site_id", "audited_on", "lines_counted", "lines_expected"),
    unique_fields=("site_id", "audited_on"),
)

TOOL_CALIBRATION = declarations.chain(
    "ops",
    name="tool_calibration",
    fields=declarations.field_spec(
        "text:tool_ref", "day:calibrated_on", "day:expires_on", "bp:error_bp", "bp:limit_bp"
    ),
    states=("booked", "calibrated", "returned"),
    readonly_fields=("tool_ref", "calibrated_on"),
    summary_fields=("tool_ref", "calibrated_on", "expires_on", "error_bp"),
    unique_fields=("tool_ref", "calibrated_on"),
)

VEHICLE_REPLACEMENT = declarations.chain(
    "commercial",
    name="vehicle_replacement",
    fields=declarations.field_spec(
        "text:vehicle_ref", "int:mileage_km", "int:threshold_km", "cents:budget_cents", "day:due_on"
    ),
    states=("proposed", "approved", "ordered"),
    readonly_fields=("vehicle_ref", "mileage_km"),
    summary_fields=("vehicle_ref", "mileage_km", "threshold_km", "budget_cents"),
    unique_fields=("vehicle_ref",),
)

ENTITIES = (INSURANCE_VALUATION, SPARES_AUDIT, TOOL_CALIBRATION, VEHICLE_REPLACEMENT)
