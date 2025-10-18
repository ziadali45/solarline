"""
Mounting hardware: Rails, clamps, ballast and tracker drives hold modules at design tilt
through design wind.
"""

from __future__ import annotations

from solarline import declarations

MOUNTING_RAIL = declarations.chain(
    "engineering",
    name="mounting_rail",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:rail_ref", "int:length_mm", "int:span_mm", "int:max_span_mm"
    ),
    states=("specified", "installed", "inspected"),
    readonly_fields=("site_id", "rail_ref"),
    summary_fields=("site_id", "rail_ref", "length_mm", "span_mm"),
    unique_fields=("site_id", "rail_ref"),
)

CLAMP_RECORD = declarations.chain(
    "engineering",
    name="clamp_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:clamp_ref",
        "int:torque_nm_x10",
        "int:required_torque_nm_x10",
        "int:clamp_count",
    ),
    states=("fitted", "torqued", "verified"),
    readonly_fields=("site_id", "clamp_ref"),
    summary_fields=("site_id", "clamp_ref", "torque_nm_x10", "required_torque_nm_x10"),
    unique_fields=("site_id", "clamp_ref"),
)

BALLAST_BLOCK = declarations.chain(
    "engineering",
    name="ballast_block",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:block_ref",
        "int:mass_kg",
        "int:required_mass_kg",
        "int:block_count",
    ),
    states=("placed", "checked", "accepted"),
    readonly_fields=("site_id", "block_ref"),
    summary_fields=("site_id", "block_ref", "mass_kg", "required_mass_kg"),
    unique_fields=("site_id", "block_ref"),
)

TRACKER_DRIVE = declarations.chain(
    "engineering",
    name="tracker_drive",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:drive_ref",
        "int:rows_driven",
        "int:rated_rows",
        "int:backlash_deg_x10",
        "int:limit_deg_x10",
    ),
    states=("installed", "commissioned", "active", "faulted"),
    readonly_fields=("site_id", "drive_ref"),
    summary_fields=("site_id", "drive_ref", "rows_driven", "rated_rows"),
    unique_fields=("site_id", "drive_ref"),
)

ENTITIES = (MOUNTING_RAIL, CLAMP_RECORD, BALLAST_BLOCK, TRACKER_DRIVE)
