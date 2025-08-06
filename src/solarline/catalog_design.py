"""
Electrical design review: Designs are checked before they are built: reviews, cable
schedules, protection coordination and earthing.
"""

from __future__ import annotations

from solarline import declarations

ELECTRICAL_DESIGN_REVIEW = declarations.chain(
    "engineering",
    name="electrical_design_review",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("drawing_ref"),
        declarations.integer("revision", minimum=0),
        declarations.integer("open_comments", minimum=0),
        declarations.text("reviewer"),
    ),
    states=("draft", "in_review", "approved", "superseded"),
    readonly_fields=("site_id", "drawing_ref"),
    summary_fields=("site_id", "drawing_ref", "revision", "open_comments"),
    unique_fields=("site_id", "drawing_ref", "revision"),
)

CABLE_SCHEDULE = declarations.chain(
    "engineering",
    name="cable_schedule",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("circuit_ref"),
        declarations.integer("length_m", minimum=0),
        declarations.integer("size_mm2_x10", minimum=0),
        declarations.integer("voltage_drop_bp", minimum=0),
        declarations.integer("limit_bp", minimum=0),
    ),
    states=("draft", "checked", "issued"),
    readonly_fields=("site_id", "circuit_ref"),
    summary_fields=("site_id", "circuit_ref", "length_m", "size_mm2_x10"),
    unique_fields=("site_id", "circuit_ref"),
)

PROTECTION_COORDINATION_STUDY = declarations.chain(
    "engineering",
    name="protection_coordination_study",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("studied_on"),
        declarations.integer("fault_current_a", minimum=0),
        declarations.integer("breaker_rating_a", minimum=0),
        declarations.integer("grading_margin_ms", minimum=0),
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "studied_on"),
    summary_fields=("site_id", "studied_on", "fault_current_a", "breaker_rating_a"),
    unique_fields=("site_id", "studied_on"),
)

EARTHING_DESIGN = declarations.chain(
    "engineering",
    name="earthing_design",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("electrode_count", minimum=0),
        declarations.integer("target_milliohm", minimum=0),
        declarations.integer("calculated_milliohm", minimum=0),
        declarations.text("soil_ref"),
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
