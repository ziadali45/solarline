"""
Electrical design review: Designs are checked before they are built: reviews, cable
schedules, protection coordination and earthing.
"""

from __future__ import annotations

from solarline import declarations

ELECTRICAL_DESIGN_REVIEW = declarations.chain(
    "engineering",
    name="electrical_design_review",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:drawing_ref", "int:revision", "int:open_comments", "text:reviewer"
    ),
    states=("draft", "in_review", "approved", "superseded"),
    readonly_fields=("site_id", "drawing_ref"),
    summary_fields=("site_id", "drawing_ref", "revision", "open_comments"),
    unique_fields=("site_id", "drawing_ref", "revision"),
)

CABLE_SCHEDULE = declarations.chain(
    "engineering",
    name="cable_schedule",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:circuit_ref",
        "int:length_m",
        "int:size_mm2_x10",
        "int:voltage_drop_bp",
        "int:limit_bp",
    ),
    states=("draft", "checked", "issued"),
    readonly_fields=("site_id", "circuit_ref"),
    summary_fields=("site_id", "circuit_ref", "length_m", "size_mm2_x10"),
    unique_fields=("site_id", "circuit_ref"),
)

PROTECTION_COORDINATION_STUDY = declarations.chain(
    "engineering",
    name="protection_coordination_study",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:studied_on",
        "int:fault_current_a",
        "int:breaker_rating_a",
        "int:grading_margin_ms",
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "studied_on"),
    summary_fields=("site_id", "studied_on", "fault_current_a", "breaker_rating_a"),
    unique_fields=("site_id", "studied_on"),
)

EARTHING_DESIGN = declarations.chain(
    "engineering",
    name="earthing_design",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:electrode_count",
        "int:target_milliohm",
        "int:calculated_milliohm",
        "text:soil_ref",
    ),
    states=("draft", "approved", "built"),
    readonly_fields=("site_id", "electrode_count"),
    summary_fields=("site_id", "electrode_count", "target_milliohm", "calculated_milliohm"),
    unique_fields=("site_id", "soil_ref"),
)

ENTITIES = (
    ELECTRICAL_DESIGN_REVIEW,
    CABLE_SCHEDULE,
    PROTECTION_COORDINATION_STUDY,
    EARTHING_DESIGN,
)
