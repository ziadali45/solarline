"""
Mounting hardware: Rails, clamps, ballast and tracker drives hold modules at design tilt
through design wind.
"""

from __future__ import annotations

from solarline import declarations

MOUNTING_RAIL = declarations.chain(
    "engineering",
    name="mounting_rail",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("rail_ref"),
        declarations.integer("length_mm", minimum=0),
        declarations.integer("span_mm", minimum=0),
        declarations.integer("max_span_mm", minimum=0),
    ),
    states=("specified", "installed", "inspected"),
    readonly_fields=("site_id", "rail_ref"),
    summary_fields=("site_id", "rail_ref", "length_mm", "span_mm"),
    unique_fields=("site_id", "rail_ref"),
)

CLAMP_RECORD = declarations.chain(
    "engineering",
    name="clamp_record",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("clamp_ref"),
        declarations.integer("torque_nm_x10", minimum=0),
        declarations.integer("required_torque_nm_x10", minimum=0),
        declarations.integer("clamp_count", minimum=0),
    ),
    states=("fitted", "torqued", "verified"),
    readonly_fields=("site_id", "clamp_ref"),
    summary_fields=("site_id", "clamp_ref", "torque_nm_x10", "required_torque_nm_x10"),
    unique_fields=("site_id", "clamp_ref"),
)

BALLAST_BLOCK = declarations.chain(
    "engineering",
    name="ballast_block",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("block_ref"),
        declarations.integer("mass_kg", minimum=0),
        declarations.integer("required_mass_kg", minimum=0),
        declarations.integer("block_count", minimum=0),
    ),
    states=("placed", "checked", "accepted"),
    readonly_fields=("site_id", "block_ref"),
    summary_fields=("site_id", "block_ref", "mass_kg", "required_mass_kg"),
    unique_fields=("site_id", "block_ref"),
)

TRACKER_DRIVE = declarations.chain(
    "engineering",
    name="tracker_drive",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("drive_ref"),
        declarations.integer("rows_driven", minimum=0),
        declarations.integer("rated_rows", minimum=0),
        declarations.integer("backlash_deg_x10", minimum=0),
        declarations.integer("limit_deg_x10", minimum=0),
    ),
    states=("installed", "commissioned", "active", "faulted"),
    readonly_fields=("site_id", "drive_ref"),
    summary_fields=("site_id", "drive_ref", "rows_driven", "rated_rows"),
    unique_fields=("site_id", "drive_ref"),
)

ENTITIES = (MOUNTING_RAIL, CLAMP_RECORD, BALLAST_BLOCK, TRACKER_DRIVE)
