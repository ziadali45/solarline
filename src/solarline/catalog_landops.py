"""
Land operations: Access tracks, drainage ditches, fencing and grazing keep the leased
land workable and the landlord relationship intact.
"""

from __future__ import annotations

from solarline import declarations

ACCESS_TRACK_INSPECTION = declarations.chain(
    "ops",
    name="access_track_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:inspected_on",
        "int:rut_depth_mm",
        "int:limit_mm",
        "enum:verdict:pass|repair|close",
    ),
    states=("scheduled", "inspected", "closed"),
    readonly_fields=("site_id", "inspected_on"),
    summary_fields=("site_id", "inspected_on", "rut_depth_mm", "limit_mm"),
    unique_fields=("site_id", "inspected_on"),
)

DRAINAGE_DITCH_CLEARANCE = declarations.chain(
    "ops",
    name="drainage_ditch_clearance",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:cleared_on", "int:length_m", "int:planned_m", "cents:cost_cents"
    ),
    states=("planned", "cleared", "verified"),
    readonly_fields=("site_id", "cleared_on"),
    summary_fields=("site_id", "cleared_on", "length_m", "planned_m"),
    unique_fields=("site_id", "cleared_on"),
)

FENCE_INSPECTION = declarations.chain(
    "ops",
    name="fence_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:inspected_on",
        "int:breaches",
        "int:posts_checked",
        "enum:condition:intact|breached|repaired",
    ),
    states=("scheduled", "inspected", "closed"),
    readonly_fields=("site_id", "inspected_on"),
    summary_fields=("site_id", "inspected_on", "breaches", "posts_checked"),
    unique_fields=("site_id", "inspected_on"),
)

GRAZING_AGREEMENT = declarations.chain(
    "commercial",
    name="grazing_agreement",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:grazer", "int:sheep_count", "int:max_sheep", "day:expires_on"
    ),
    states=("draft", "active", "ended"),
    readonly_fields=("site_id", "grazer"),
    summary_fields=("site_id", "grazer", "sheep_count", "max_sheep"),
    unique_fields=("site_id", "grazer"),
)

ENTITIES = (ACCESS_TRACK_INSPECTION, DRAINAGE_DITCH_CLEARANCE, FENCE_INSPECTION, GRAZING_AGREEMENT)
